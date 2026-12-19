"""Optional AWS setup: create the three proposed DynamoDB tables.

Run only after installing boto3 and configuring AWS credentials/region:
    py create_dynamodb_tables.py
"""
try:
    import boto3
    from botocore.exceptions import ClientError
except ImportError as exc:
    raise SystemExit("Install optional AWS dependency first: py -m pip install boto3") from exc

dynamodb = boto3.client("dynamodb")

TABLES = [
    {
        "TableName": "OrderState",
        "KeySchema": [{"AttributeName":"order_id","KeyType":"HASH"}],
        "AttributeDefinitions": [{"AttributeName":"order_id","AttributeType":"S"}],
        "BillingMode": "PAY_PER_REQUEST",
    },
    {
        "TableName": "ProcessedEvents",
        "KeySchema": [{"AttributeName":"event_id","KeyType":"HASH"}],
        "AttributeDefinitions": [{"AttributeName":"event_id","AttributeType":"S"}],
        "BillingMode": "PAY_PER_REQUEST",
    },
    {
        "TableName": "CityKPI",
        "KeySchema": [
            {"AttributeName":"city","KeyType":"HASH"},
            {"AttributeName":"metric_window","KeyType":"RANGE"},
        ],
        "AttributeDefinitions": [
            {"AttributeName":"city","AttributeType":"S"},
            {"AttributeName":"metric_window","AttributeType":"S"},
        ],
        "BillingMode": "PAY_PER_REQUEST",
    },
]

for definition in TABLES:
    try:
        dynamodb.create_table(**definition)
        print(f"Creating {definition['TableName']}...")
    except dynamodb.exceptions.ResourceInUseException:
        print(f"{definition['TableName']} already exists; skipping.")
print("Table creation requests submitted. Check table status in the AWS console.")
