from flask import Flask, render_template, request, redirect, url_for, flash
import boto3
import uuid
from datetime import datetime
from decimal import Decimal
import os

app = Flask(__name__)
app.secret_key = "mysecretkey123"

# AWS settings
AWS_REGION = "ap-southeast-2"
TABLE_NAME = "expenses"
BUCKET_NAME = "expense-tracker-bucket-001"

# connect to dynamodb
dynamodb = boto3.resource('dynamodb', region_name=AWS_REGION)
table = dynamodb.Table(TABLE_NAME)

# connect to s3
s3 = boto3.client('s3', region_name=AWS_REGION)

# list of categories
categories = ["Food", "Transport", "Shopping", "Bills", "Health", "Education", "Other"]


# home page - shows all expenses
@app.route('/')
def home():
    try:
        response = table.scan()
        items = response['Items']

        # convert decimal to float so we can do math
        for item in items:
            item['amount'] = float(item['amount'])

        # sort by date (newest first)
        items.sort(key=lambda x: x['date'], reverse=True)

        # calculate total
        total = 0
        for item in items:
            total = total + item['amount']

        return render_template('home.html', expenses=items, total=total, categories=categories)
    except Exception as e:
        flash("Error loading expenses: " + str(e))
        return render_template('home.html', expenses=[], total=0, categories=categories)


# add new expense
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        try:
            amount = request.form['amount']
            category = request.form['category']
            date = request.form['date']
            description = request.form['description']

            # generate unique id
            new_id = str(uuid.uuid4())

            # save to dynamodb
            table.put_item(Item={
                'expense_id': new_id,
                'amount': Decimal(amount),
                'category': category,
                'date': date,
                'description': description
            })

            flash("Expense added successfully")
            return redirect(url_for('home'))
        except Exception as e:
            flash("Error: " + str(e))
            return redirect(url_for('add'))

    today = datetime.today().strftime('%Y-%m-%d')
    return render_template('add.html', categories=categories, today=today)


# edit expense
@app.route('/edit/<expense_id>', methods=['GET', 'POST'])
def edit(expense_id):
    if request.method == 'POST':
        try:
            amount = request.form['amount']
            category = request.form['category']
            date = request.form['date']
            description = request.form['description']

            # update item in dynamodb
            table.update_item(
                Key={'expense_id': expense_id},
                UpdateExpression="SET amount=:a, category=:c, #d=:dt, description=:desc",
                ExpressionAttributeNames={'#d': 'date'},
                ExpressionAttributeValues={
                    ':a': Decimal(amount),
                    ':c': category,
                    ':dt': date,
                    ':desc': description
                }
            )
            flash("Expense updated")
            return redirect(url_for('home'))
        except Exception as e:
            flash("Error: " + str(e))

    # get the existing expense to show in form
    response = table.get_item(Key={'expense_id': expense_id})
    if 'Item' not in response:
        flash("Expense not found")
        return redirect(url_for('home'))

    expense = response['Item']
    expense['amount'] = float(expense['amount'])
    return render_template('edit.html', expense=expense, categories=categories)


# delete expense
@app.route('/delete/<expense_id>')
def delete(expense_id):
    try:
        table.delete_item(Key={'expense_id': expense_id})
        flash("Expense deleted")
    except Exception as e:
        flash("Error: " + str(e))
    return redirect(url_for('home'))


# filter by category
@app.route('/category/<cat>')
def filter_by_category(cat):
    try:
        response = table.scan()
        items = response['Items']

        # filter items by category
        filtered = []
        for item in items:
            if item['category'] == cat:
                item['amount'] = float(item['amount'])
                filtered.append(item)

        filtered.sort(key=lambda x: x['date'], reverse=True)

        total = 0
        for item in filtered:
            total = total + item['amount']

        return render_template('home.html', expenses=filtered, total=total,
                               categories=categories, selected=cat)
    except Exception as e:
        flash("Error: " + str(e))
        return redirect(url_for('home'))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
