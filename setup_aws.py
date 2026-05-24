import boto3

# AWS settings (must match app.py)
AWS_REGION = "ap-southeast-2"
TABLE_NAME = "expenses"
BUCKET_NAME = "expense-tracker-bucket-001"


def create_table():
    dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)

    # check if table already exists
    existing_tables = [t.name for t in dynamodb.tables.all()]
    if TABLE_NAME in existing_tables:
        print("Table already exists")
        return

    table = dynamodb.create_table(
        TableName=TABLE_NAME,
        KeySchema=[
            {'AttributeName': 'expense_id', 'KeyType': 'HASH'}
        ],
        AttributeDefinitions=[
            {'AttributeName': 'expense_id', 'AttributeType': 'S'}
        ],
        BillingMode='PAY_PER_REQUEST'
    )

    table.wait_until_exists()
    print("Table created")


def create_bucket():
    s3 = boto3.client('s3', region_name=AWS_REGION)
    try:
        s3.create_bucket(
            Bucket=BUCKET_NAME,
            CreateBucketConfiguration={'LocationConstraint': AWS_REGION}
        )
        print("Bucket created")
    except Exception as e:
        print("Bucket error: " + str(e))


if __name__ == '__main__':
    print("Setting up AWS...")
    create_table()
    create_bucket()
    print("Done")
