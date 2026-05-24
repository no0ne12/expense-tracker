Personal Expense Tracker
========================

A simple web app to track personal expenses using Python Flask and AWS.

Features:
- Add expense (amount, category, date, description)
- View all expenses
- Edit expense
- Delete expense
- Filter by category

AWS Services used:
- EC2 - to host the app
- DynamoDB - to store expense data
- S3 - for cloud storage

How to run:
-----------

1. Install python and pip on EC2:
   sudo yum install python3 python3-pip -y

2. Install required libraries:
   pip3 install -r requirements.txt

3. Configure AWS credentials (use aws configure or IAM role on EC2).

4. Create the DynamoDB table and S3 bucket by running:
   python3 setup_aws.py

5. Run the app:
   python3 app.py

6. Open in browser:
   http://<your-ec2-ip>:5000

Note: Make sure port 5000 is open in the EC2 security group.
