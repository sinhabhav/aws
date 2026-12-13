# Delete the deployed runtime and its ECR repository
print("🧹 Cleaning up resources...")

agentcore_control_client = boto3.client('bedrock-agentcore-control', region_name=region)
ecr_client = boto3.client('ecr', region_name=region)

# Delete AgentCore Runtime
try:
    agentcore_control_client.delete_agent_runtime(agentRuntimeId=launch_result.agent_id)
    print("✅ AgentCore Runtime deleted")
    record_progress("cleanup_done", agent_id=launch_result.agent_id)
except Exception as e:
    print(f"⚠️ Could not delete runtime: {e}")

# Delete ECR repository
try:
    ecr_client.delete_repository(
        repositoryName=launch_result.ecr_uri.split('/')[-1].split(':')[0],
        force=True
    )
    print("✅ ECR repository deleted")
except Exception as e:
    print(f"⚠️ Could not delete ECR repo: {e}")

print("")
print("🎉 Cleanup complete!")
