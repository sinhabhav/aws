**Create DynamoDB Table and a Lambda function.**

Setup:
In lambda function, set environment variable:
TABLE_NAME:lambda-dynamodb-basics

{ "action": "check_connectivity" }
>> {
  "statusCode": 200,
  "body": "{\"message\": \"Connected!\", \"table\": \"lambda-dynamodb-basics\", \"status\": \"ACTIVE\"}"
}

**Create Read Delete**

PUT:
{ "action": "put_item", "id": "test-1", "name": "Item-1" }
>> {
  "statusCode": 200,
  "body": "{\"message\": \"Item created\", \"id\": \"test-1\"}"
}

GET:
{ "action": "get_item", "id": "test-1" }
>> {
  "statusCode": 200,
  "body": "{\"item\": {\"id\": {\"S\": \"test-1\"}, \"name\": {\"S\": \"Item-1\"}}}"
}

DELETE:
{ "action": "delete_item", "id": "test-1" }
>> {
  "statusCode": 200,
  "body": "{\"message\": \"Item deleted\", \"id\": \"test-1\"}"
}

GET DELETED:
{ "action": "get_item", "id": "test-1" }
>> {
  "statusCode": 404,
  "body": "{\"error\": \"Item not found\", \"id\": \"test-1\"}"
}

Some code pieces explained:

boto3.client("dynamodb") - There's no "connection string", host, port, username, or password like you'd need for a traditional database 
- the client automatically authenticates using the Execution Role attached to this Lambda function.
As long as that role has DynamoDB permissions, ddb can talk to any DynamoDB table in this account/region.

Put Item - For {"S": item_id} - "S" means String. Use {"N": "5"}, for a boolean {"BOOL": true} etc. 
id in the put_item must match the Partition Key.
If same id already exists, put_item overwrites it.

Get Item - If item does not exist, by default, nothing will be returned.
Similarly, put and delete, does not return error for non-existant data.


