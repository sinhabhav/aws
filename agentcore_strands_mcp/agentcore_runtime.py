import json
import time
import boto3
from botocore.exceptions import ClientError

iam = boto3.client("iam")
sts = boto3.client("sts")

account_id = sts.get_caller_identity()["Account"]
region = boto3.session.Session().region_name or "us-east-1"

RUNTIME_ROLE_NAME = "AgentCoreRuntimeRole"
CODEBUILD_ROLE_NAME = "AgentCoreCodeBuildRole"

# 1. Trust Policies (Exact AWS service principals)
runtime_trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {"Service": "https://amazonaws.com"},
            "Action": "sts:AssumeRole",
        }
    ],
}

codebuild_trust_policy = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Principal": {"Service": "https://amazonaws.com"},
            "Action": "sts:AssumeRole",
        }
    ],
}

# 2. Inline Permissions Policies
runtime_permissions = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "EcrPull",
            "Effect": "Allow",
            "Action": [
                "ecr:GetAuthorizationToken",
                "ecr:BatchCheckLayerAvailability",
                "ecr:GetDownloadUrlForLayer",
                "ecr:BatchGetImage",
            ],
            "Resource": "*",
        },
        {
            "Sid": "RuntimeLogs",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
                "logs:DescribeLogStreams",
            ],
            "Resource": f"arn:aws:logs:{region}:{account_id}:log-group:/aws/bedrock-agentcore/*",
        },
        {
            "Sid": "Observability",
            "Effect": "Allow",
            "Action": [
                "xray:PutTraceSegments",
                "xray:PutTelemetryRecords",
                "xray:GetSamplingRules",
                "xray:GetSamplingTargets",
                "cloudwatch:PutMetricData",
            ],
            "Resource": "*",
        },
        {
            "Sid": "BedrockInvoke",
            "Effect": "Allow",
            "Action": [
                "bedrock:InvokeModel",
                "bedrock:InvokeModelWithResponseStream",
                "bedrock:Converse",
                "bedrock:ConverseStream",
            ],
            "Resource": "*",
        },
        {
            "Sid": "BedrockMarketplaceSubscribe",
            "Effect": "Allow",
            "Action": [
                "aws-marketplace:ViewSubscriptions",
                "aws-marketplace:Subscribe",
                "aws-marketplace:Unsubscribe",
            ],
            "Resource": "*",
        },
        {
            "Sid": "AgentCoreWorkloadIdentity",
            "Effect": "Allow",
            "Action": [
                "bedrock-agentcore:GetWorkloadAccessToken",
                "bedrock-agentcore:GetWorkloadAccessTokenForJWT",
                "bedrock-agentcore:GetWorkloadAccessTokenForUserId",
                "bedrock-agentcore:GetResourceOauth2Token",
                "bedrock-agentcore:GetResourceApiKey",
            ],
            "Resource": "*",
        },
        {
            "Sid": "S3VectorsAccess",
            "Effect": "Allow",
            "Action": ["s3vectors:*"],
            "Resource": "*",
        },
    ],
}

codebuild_permissions = {
    "Version": "2012-10-17",
    "Statement": [
        {
            "Sid": "EcrAuth",
            "Effect": "Allow",
            "Action": "ecr:GetAuthorizationToken",
            "Resource": "*",
        },
        {
            "Sid": "EcrPush",
            "Effect": "Allow",
            "Action": [
                "ecr:BatchCheckLayerAvailability",
                "ecr:BatchGetImage",
                "ecr:GetDownloadUrlForLayer",
                "ecr:PutImage",
                "ecr:InitiateLayerUpload",
                "ecr:UploadLayerPart",
                "ecr:CompleteLayerUpload",
            ],
            "Resource": f"arn:aws:ecr:{region}:{account_id}:repository/bedrock-agentcore-*",
        },
        {
            "Sid": "CodeBuildLogs",
            "Effect": "Allow",
            "Action": [
                "logs:CreateLogGroup",
                "logs:CreateLogStream",
                "logs:PutLogEvents",
            ],
            "Resource": [
                f"arn:aws:logs:{region}:{account_id}:log-group:/aws/codebuild/bedrock-agentcore-*",
                f"arn:aws:logs:{region}:{account_id}:log-group:/aws/codebuild/bedrock-agentcore-*:*",
            ],
        },
        {
            "Sid": "S3Source",
            "Effect": "Allow",
            "Action": [
                "s3:GetObject",
                "s3:PutObject",
                "s3:ListBucket",
                "s3:GetBucketLocation",
                "s3:CreateBucket",
            ],
            "Resource": [
                f"arn:aws:s3:::bedrock-agentcore-codebuild-sources-{account_id}-{region}",
                f"arn:aws:s3:::bedrock-agentcore-codebuild-sources-{account_id}-{region}/*",
            ],
        },
    ],
}


def ensure_role(role_name, trust_policy, policy_name, permissions_policy):
    try:
        resp = iam.create_role(
            RoleName=role_name,
            AssumeRolePolicyDocument=json.dumps(trust_policy),
            Description=f"Service role for Bedrock AgentCore ({role_name})",
        )
        arn = resp["Role"]["Arn"]
        print(f"✅ Created role: {arn}")
        time.sleep(10)  # Wait for IAM global propagation
    except ClientError as e:
        if e.response["Error"]["Code"] == "EntityAlreadyExists":
            iam.update_assume_role_policy(
                RoleName=role_name,
                PolicyDocument=json.dumps(trust_policy),
            )
            arn = iam.get_role(RoleName=role_name)["Role"]["Arn"]
            print(f"✅ Updated existing role: {arn}")
        else:
            raise

    iam.put_role_policy(
        RoleName=role_name,
        PolicyName=policy_name,
        PolicyDocument=json.dumps(permissions_policy),
    )
    return arn


execution_role_arn = ensure_role(
    RUNTIME_ROLE_NAME,
    runtime_trust_policy,
    "AgentCoreRuntimePolicy",
    runtime_permissions,
)

codebuild_role_arn = ensure_role(
    CODEBUILD_ROLE_NAME,
    codebuild_trust_policy,
    "AgentCoreCodeBuildPolicy",
    codebuild_permissions,
)

# NEXT CELL
from pathlib import Path
import yaml
from bedrock_agentcore_starter_toolkit import Runtime

# Initialize the runtime toolkit
agentcore_runtime = Runtime()

# Configure the deployment
print("Configuring AgentCore Runtime deployment...")

agent_name = "workshop_strands_agent"

# Pass the pre-provisioned execution role and disable auto-creation
# auto_create_execution_role=False tells the toolkit not to create a brand-new IAM role from scratch, 
# and instead use the existing execution_role_arn you just passed in
response = agentcore_runtime.configure(
    entrypoint="runtime_agent.py",
    execution_role=execution_role_arn,
    auto_create_execution_role=False,
    auto_create_ecr=True,
    requirements_file="requirements.txt",
    region=region,
    agent_name=agent_name
)

# Pin codebuild.execution_role in the generated .bedrock_agentcore.yaml
config_path = Path(".bedrock_agentcore.yaml")
if config_path.exists():
    cfg = yaml.safe_load(config_path.read_text()) or {}
    agents_cfg = cfg.get("agents", {})
    agent_cfg = agents_cfg.get(agent_name, {})
    codebuild_cfg = agent_cfg.setdefault("codebuild", {})
    codebuild_cfg["execution_role"] = codebuild_role_arn
    config_path.write_text(yaml.safe_dump(cfg, sort_keys=False))
    print(f"✅ Pinned CodeBuild execution role in {config_path}")
else:
    print(f"⚠️ {config_path} not found - configure() may have used a different path")

print("✅ Configuration complete!")
print(f"   Agent name: {agent_name}")
print(f"   Region: {region}")
print(f"   Execution role: {execution_role_arn}")
print(f"   CodeBuild role: {codebuild_role_arn}")


# Launch the agent to AgentCore Runtime
print("🚀 Launching agent to AgentCore Runtime...")
print("   This will:")
print("   1. Build a Docker container")
print("   2. Push to Amazon ECR")
print("   3. Create AgentCore Runtime endpoint")
print("")
print("⏳ This may take 5-10 minutes...")

launch_result = agentcore_runtime.launch()

print("")
print("✅ Launch complete!")
print(f"   Agent ARN: {launch_result.agent_arn}")
print(f"   Agent ID: {launch_result.agent_id}")
record_progress("runtime_launched", agent_id=launch_result.agent_id)

# Wait for the agent to be ready
import time

print("⏳ Waiting for agent to be ready...")

status_response = agentcore_runtime.status()
status = status_response.endpoint['status']

end_status = ['READY', 'CREATE_FAILED', 'DELETE_FAILED', 'UPDATE_FAILED']

while status not in end_status:
    print(f"   Current status: {status}")
    time.sleep(15)
    status_response = agentcore_runtime.status()
    status = status_response.endpoint['status']

if status == 'READY':
    print("")
    print("🎉 Agent is READY!")
    record_progress("runtime_ready")
else:
    print(f"❌ Deployment failed with status: {status}")

# Invoke the deployed agent!
print("🤖 Invoking deployed agent...")
print("="*50)

invoke_response = agentcore_runtime.invoke({
    "prompt": "What's the weather in Tokyo and what's Apple's stock price?"
})

print("Response:")
print(invoke_response['response'])
record_progress("deployed_invoked")

# Test with another query
print("🤖 Testing calculation...")
print("="*50)

invoke_response = agentcore_runtime.invoke({
    "prompt": "Calculate 15 multiply 25, then tell me the weather in London"
})

print("Response:")
print(invoke_response['response'])
