import mysql.connector
import os
import hashlib
from dotenv import load_dotenv
from datetime import datetime
load_dotenv()
#class Fin created
class Fin:
    def __init__(self,name):
        self.name=name
        self.password=None
        self.expenses=[]
        self.income=0
        self.budget=0
        self.connection=mysql.connector.connect(
          host=os.getenv("DB_HOST"),
          user=os.getenv("DB_USER"),
          password=os.getenv("DB_PASSWORD"),
          database=os.getenv("DB_NAME")
        )
        self.cursor=self.connection.cursor()
        self.cursor.execute("""
          CREATE TABLE IF NOT EXISTS users (
          id INT PRIMARY KEY AUTO_INCREMENT,
          name VARCHAR(100),
          password VARCHAR(100)
          )
          """)
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS expenses (
        id INT PRIMARY KEY AUTO_INCREMENT,
        amount DECIMAL(10,2),
        category VARCHAR(50),
        expense_date DATE
        )
        """)
        self.cursor.execute("""
          CREATE TABLE IF NOT EXISTS income (
          id INT PRIMARY KEY AUTO_INCREMENT,
          amount DECIMAL(10,2),
          income_date DATE
          )
          """)
        self.cursor.execute("""
           CREATE TABLE IF NOT EXISTS budget (
             id INT PRIMARY KEY AUTO_INCREMENT,
             amount DECIMAL(10,2),
             budget_date DATE
             )
             """)
        self.connection.commit()
        self.cursor.execute("""
          SELECT amount,category,expense_date
          FROM expenses
          """)
        rows=self.cursor.fetchall()
        for row in rows:
           self.expenses.append({"category":row[1],"amount":row[0],"date":row[2]})
        self.cursor.execute("""
          SELECT password FROM users 
          WHERE name=%s""",
          (self.name,)
            )
        user_data=self.cursor.fetchone()
        if user_data:
          print("existing user found.")
        else:
          self.set_password()

    def greet(self):
        print(f"Hello I am {self.name} 🤖")
        #set password through hashlib for security
    def set_password(self):                           
        new_password=input("set your password:-")
        confirm_password=input("confirm your password:-")
        if new_password==confirm_password:
         hashed_password=hashlib.sha256(new_password.encode()).hexdigest()
         self.password=hashed_password
         self.cursor.execute("""
          INSERT INTO users (name, password) VALUES (%s, %s)
          """, (self.name, hashed_password)
          )
         self.connection.commit()
         print(f"{self.name}: password set successfully")
        else:
         print(f"{self.name}: password does not match") 
         #authenticate the password   
    def authenticate(self):
       password=input("enter password to access FinBot:")
       hashed_password=hashlib.sha256(password.encode()).hexdigest()
       self.cursor.execute("""
       SELECT password FROM users
       WHERE name=%s """,
       (self.name,)
       )
       user_data=self.cursor.fetchone()
       if user_data and hashed_password == user_data[0]:
          print(f"{self.name}: access granted")     
          return True
       else:
          print(f"{self.name}:  access denied")
          return False
    def respond(self):
        if not self.authenticate():
           return
        print(self.expenses)
        while True:
         user_input=input("You: ").lower()
         if user_input=="hello":
            print(f"{self.name}: Hello!")
         elif user_input=="what is your name":
            print(f"{self.name}: i am FinBot 🤖") 
         elif user_input=="what can you do":
            print(f"{self.name}: i can track your expenses,income and budget")  

            #Add expense-Amount and category
         elif user_input=="add expense":  
            while True:
              try:
               amount=float(input("enter amount:"))
               if amount<=0:
                print("amount must be greater than 0")
                continue
               break
              except ValueError:
               print("please enter a valid numeric amount")
               continue
            while True:
               category=input("enter expense category: ")
               if category:
                  break
               print("category cannot be empty")
            current_date=datetime.now().strftime("%Y-%m-%d")
            sql="""
            INSERT INTO expenses (amount,category,expense_date) VALUES (%s, %s, %s)"""
            values = (
               amount,
               category,
               current_date
            )
            try:
             self.cursor.execute(sql,values)
             self.connection.commit()
             self.expenses.append({"category":category,"amount":amount,"date":current_date})
             print(f"{self.name}: ₹{amount} expense added under {category}") 
            except mysql.connector.Error as e:
               print(f"database error: {e}") 
            if self.budget>0:
               self.cursor.execute("""
                  SELECT SUM(amount)
                  FROM expenses
                  """)
               total_expense=self.cursor.fetchone()[0]
               if total_expense is None:
                   total_expense=0
               if total_expense>self.budget:    
                   print(f"{self.name}: ⚠️ you have exceeded your monthly budget!") 

            #view expenses              
         elif user_input=="view expense":
            try:
             self.cursor.execute("""
             SELECT amount,category,expense_date
             FROM expenses
             ORDER BY expense_date DESC
             """)
             expenses=self.cursor.fetchall()
             for expense in expenses:
              print(f"{expense[1]}-> ₹{expense[0]} ->{expense[2]}") 
            except mysql.connector.Error as e:
             print(f"database error: {e}")
          
            #total expense
         elif user_input=="total expense":
            try:
              self.cursor.execute("""
              SELECT SUM(amount)
              FROM expenses
              """)
              total=self.cursor.fetchone()[0]
              if total is None:
               total=0
              print(f"{self.name}: your total expense is ₹{total}")
            except mysql.connector.Error as e:
             print(f"database error: {e}")

            #category total
         elif user_input=="category total":
            try:
             self.cursor.execute("""
              SELECT category,SUM(amount)
              FROM expenses
              GROUP BY category
              """)
             category_totals=self.cursor.fetchall()
             for category,total in category_totals:
              print(f"{self.name}: {category} ->₹{total}")
            except mysql.connector.Error as e:
             print(f"database error: {e}")

             #monthly expenses
         elif user_input=="monthly expense":
           try:
            self.cursor.execute("""
            SELECT SUM(amount)
            FROM expenses
            WHERE MONTH(expense_date)=MONTH(CURDATE())
            AND YEAR(expense_date)=YEAR(CURDATE())
            """)
            monthly_total=self.cursor.fetchone()[0]
            if monthly_total is None:
             monthly_total=0
            print(f"{self.name}: your monthly expense is ₹{monthly_total}")         
           except mysql.connector.Error as e:
            print(f"database error: {e}")

            #delete expense 
         elif user_input=="delete expense":
            try:
             expense_number=int(input("enter expense number"))
            except ValueError:
             print(f"{self.name}: please enter a valid number")
             continue 
             index=expense_number-1
            if index<0 or index>=len(self.expenses):
               print("invalid expense number")
            else:
               expense=self.expenses[index]
               self.cursor.execute("""
                   DELETE FROM expenses
                   WHERE amount=%s AND category=%s AND expense_date=%s""",
                  (
                      expense["amount"],
                      expense["category"],
                      expense["date"]
                   ))
               self.connection.commit()
               self.expenses.pop(index)
               print(f"{self.name}: expense deleted successfully!")

               #edit expense
         elif user_input=="edit expense":
            try:
             expense_number=int(input("enter expense number:"))
            except ValueError:
              print(f"{self.name}: please enter a valid number") 
              continue
            index=expense_number-1
            if index<0 or index>=len(self.expenses):
               print("invalid expense number")
            else:
             expense=self.expenses[index]
             new_amount=float(input("enter new amount:"))
             self.cursor.execute("""
               UPDATE expenses
               SET amount=%s
               WHERE amount=%s AND category=%s AND expense_date=%s""",
               (
                  new_amount,
                  expense["amount"],
                  expense["category"],
                  expense["date"]
               ))
             self.connection.commit()
             self.expenses[index]["amount"]=new_amount
             print(f"{self.name}: expense updated!")

             #add income
         elif user_input=="add income":
            while True:
               try:
                amount=float(input("enter income:"))
                if amount<=0:
                   print("income must be greater than 0")
                   continue
                break
               except ValueError:
                  print("please enter a valid numeric income")
                  continue
            try:   
             self.cursor.execute("""
                INSERT INTO income (amount, income_date)
                VALUES (%s, CURDATE())
                """, (amount,))
             self.connection.commit()   
             self.income+=amount
             print(f"{self.name}: ₹{amount} income added successfully") 
            except mysql.connector.Error as e: 
               print(f"database error: {e}")

            #view income
         elif user_input=="view income":
            try:
             self.cursor.execute("""
             SELECT SUM(amount)
             FROM income
             """)
             total_income=self.cursor.fetchone()[0]
             if total_income is None:
               total_income=0
             print(f"{self.name}: you total income is ₹{total_income}")   
            except mysql.connector.Error as e:
               print(f"database error: {e}")

            #balance the income after all expenses
         elif user_input=="balance":
            try:
             self.cursor.execute("""
             SELECT SUM(amount)
             FROM income""")
             total_income=self.cursor.fetchone()[0]
             if total_income is None:
               total_income=0
             self.cursor.execute("""
              SELECT SUM(amount)
              FROM expenses""")
             total_expense=self.cursor.fetchone()[0]
             if total_expense is None:   
              total_expense=0
             balance=total_income-total_expense
             print(f"{self.name}: your current balance is ₹{balance}")
            except mysql.connector.Error as e:
             print(f"database error: {e}")

            #set budget
         elif user_input=="set budget":
            while True:
               try:
                amount=float(input("enter monthly budget:"))
                if amount<=0:
                   print("budget must be greater than 0")
                   continue
                break
               except ValueError:
                  print("please enter a valid numeric budget")
            try:      
             self.cursor.execute("""
              INSERT INTO budget (amount,budget_date)
              VALUES (%s, CURDATE())""",
              (amount,))
             self.connection.commit()
             self.budget=amount
             print(f"{self.name}: monthly budget set to ₹{self.budget}")
            except mysql.connector.Error as e:
               print(f"database error: {e}") 

            #check budget status  
         elif user_input=="budget status":
            try:
             self.cursor.execute("""
             SELECT  SUM(amount)
             FROM budget
             WHERE MONTH(budget_date)=MONTH(CURDATE())
             AND YEAR(budget_date)=YEAR(CURDATE())
             """)
             total_budget=self.cursor.fetchone()[0]
             if total_budget is None:
               total_budget=0
             self.cursor.execute("""
             SELECT SUM(amount)
             FROM expenses
             WHERE MONTH(expense_date)=MONTH(CURDATE())
             AND YEAR(expense_date)=YEAR(CURDATE())
             """)
             total_expense=self.cursor.fetchone()[0]
             if total_expense is None:
               total_expense=0   
             remaining_budget=total_budget-total_expense
             print(f"{self.name}: your budget is ₹{total_budget}")
             print(f"{self.name}: total expense is ₹{total_expense}")
             print(f"{self.name}: ramaining budget is ₹{remaining_budget}") 
            except mysql.connector.Error as e:
              print(f"database error: {e}") 

            #search expense 
         elif user_input=="search expense":
            search_category=input("enter category to search:")
            try:
             self.cursor.execute("""
              SELECT amount,category, expense_date
              FROM expenses
              WHERE category=%s
              """, (search_category,))
             expenses=self.cursor.fetchall()
             for expense in expenses:
              print(f"{expense[1]} -> ₹{expense[0]} -> {expense[2]}") 
            except mysql.connector.Error as e:
              print(f"database error: {e}")

         elif user_input=="expense by month":
           try:
             month=int(input("enter month(1-12):"))
             year=int(input("enter year:"))
             self.cursor.execute("""
               SELECT SUM(amount)
               FROM expenses
               WHERE MONTH(expense_date)=%s
               AND YEAR(expense_date)=%s""",
               (month,year))
             total=self.cursor.fetchone()[0]
             if total is None:
               total=0
             print(f"{self.name}: total expense for month/year is ₹{total}")
           except ValueError:
             print(f"{self.name}: please enter a valid number")
           except mysql.connector.Error as e:
             print(f"database error: {e}")      

         elif user_input=="budget by month":
            try:
              month=int(input("enter month(1-12):"))
              year=int(input("enter year:"))
              self.cursor.execute("""
               SELECT SUM(amount)
               FROM budget
               WHERE MONTH(budget_date)=%s
               AND YEAR(budget_date)=%s""",
               (month,year))
              total=self.cursor.fetchone()[0]
              if total is None:
               total=0
              print(f"{self.name}: budget for month/year is ₹{total}")
            except ValueError:
              print(f"{self.name}: please enter a valid number")
            except mysql.connector.Error as e:
              print(f"database error: {e}")   
            
              
             #Help to view all commands                     
         elif user_input=="help":
            print(f"{self.name}: you can use these commands")
            print("hello")
            print("how are you")
            print("what is your name")
            print("what can you do")
            print("add expense")
            print("view expense")
            print("total expense")
            print("category total")
            print("monthly expense")
            print("search expense")
            print("edit expense")
            print("delete expense")
            print("add income")
            print("view income")
            print("balance")
            print("set budget")
            print("budget status")
            print("expense by month")
            print("budget by month")
            print("bye")      
         elif user_input=="how are you":
            print(f"{self.name}: I am fine!")
         elif user_input=="bye":
            self.cursor.close()
            self.connection.close()
            print(f"{self.name}: Goodbye!")
            break
         else:
            print(f"{self.name}: I don't understand")            
        
bot=Fin("FinBot")
bot.greet()   
bot.respond()

