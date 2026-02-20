import mysql.connector as db
from datetime import datetime

con=db.connect(user='root',password='chaitu',host='localhost',database='fruitshop')
cur=con.cursor()

fruits=["Apple","Mango","Orange","Banana","Grapes"]
quantity=[15,10,9,20,17]
s_price=[100,200,150,80,90]
c_price=[80,150,100,50,60]

for i in range(len(fruits)):
    cur.execute("insert ignore into fruits values(%s,%s,%s,%s)",(fruits[i],quantity[i],s_price[i],c_price[i]))
con.commit()

shop_profit=0

def print_table(data,headers):
    print("-"*50)
    print(" | ".join(f"{h:<12}" for h in headers))
    print("-"*50)
    for row in data:
        print(" | ".join(f"{str(x):<12}" for x in row))
    print("-"*50+"\n")

while True:
    login=int(input("Choose one option 1.Shopkeeper 2.Customer 3.Exit:"))
    if login==1:
        while True:
            option=int(input("Choose one option 1.add_item 2.remove_item 3.modify_item 4.view 5.item_profit 6.total_profit 7.exit:"))
            if option==1:
                f=input("Enter fruit to add:")
                q=int(input("Enter quantity to add:"))
                sp=int(input("Enter selling price:"))
                cp=int(input("Enter cost price:"))
                cur.execute("insert into fruits values(%s,%s,%s,%s)",(f,q,sp,cp))
                con.commit()
                print("Item added successfully")
            elif option==2:
                f=input("Enter fruit to remove:")
                cur.execute("delete from fruits where fruit_name=%s",(f,))
                con.commit()
                print("Item removed successfully")
            elif option==3:
                f=input("Enter fruit to modify:")
                m=int(input("Choose one option 1.quantity 2.price:"))
                if m==1:
                    r=int(input("Choose one option 1.increase quantity 2.decrease quantity:"))
                    kg=int(input("Enter quantity:"))
                    if r==1:
                        cur.execute("update fruits set quantity=quantity+%s where fruit_name=%s",(kg,f))
                    else:
                        cur.execute("update fruits set quantity=quantity-%s where fruit_name=%s",(kg,f))
                else:
                    r=int(input("Choose one option 1.increase price 2.decrease price:"))
                    amt=int(input("Enter amount:"))
                    if r==1:
                        cur.execute("update fruits set selling_price=selling_price+%s where fruit_name=%s",(amt,f))
                    else:
                        cur.execute("update fruits set selling_price=selling_price-%s where fruit_name=%s",(amt,f))
                con.commit()
                print("Item modified successfully")
            elif option==4:
                cur.execute("select * from fruits")
                data=cur.fetchall()
                print_table(data,["Fruit","Quantity","Selling Price","Cost Price"])
            elif option==5:
                cur.execute("select fruit_name,cost_price from fruits")
                all_fruits=cur.fetchall()
                data=[]
                for fruit,cost in all_fruits:
                    cur.execute("select quantity,sellingprice from sales where fruitname=%s",(fruit,))
                    sale=cur.fetchone()
                    if sale:
                        qty,selling_total=sale
                        profit=selling_total-(cost*qty)
                    else:
                        profit=0
                    data.append([fruit,profit])
                print_table(data,["Fruit","Profit"])
            elif option==6:
                cur.execute("select s.fruitname,s.quantity,s.sellingprice,f.cost_price from sales s join fruits f on s.fruitname=f.fruit_name")
                rows=cur.fetchall()
                total_profit=sum([row[2]-(row[3]*row[1]) for row in rows])
                print("\nTotal profit =",total_profit,"\n")
            else:
                break
            print()
    elif login==2:
        name=input("Enter your name:")
        while True:
            phone=input("Enter your mobile number:")
            if phone.isdigit() and len(phone)==10 and phone[0] in "6789":
                break
            print("Invalid phone number")
        cart={}
        while True:
            option=int(input("Choose 1.view_menu 2.add_to_cart 3.remove 4.modify 5.view_cart 6.bill 7.exit:"))
            if option==1:
                cur.execute("select fruit_name,selling_price from fruits")
                data=cur.fetchall()
                print_table(data,["Fruit","Price per kg"])
            elif option==2:
                f=input("Enter fruit to add:")
                kg=int(input("Enter how many kgs:"))
                cur.execute("select quantity,selling_price from fruits where fruit_name=%s",(f,))
                data=cur.fetchone()
                if not data or kg>data[0]:
                    print("Not enough stock")
                    continue
                cart[f]=cart.get(f,0)+kg
                cur.execute("update fruits set quantity=quantity-%s where fruit_name=%s",(kg,f))
                con.commit()
                print("Added to cart")
            elif option==3:
                f=input("Enter fruit to remove:")
                if f not in cart:
                    print("Not in cart")
                    continue
                kg=cart[f]
                cur.execute("update fruits set quantity=quantity+%s where fruit_name=%s",(kg,f))
                del cart[f]
                con.commit()
                print("Removed from cart")
            elif option==4:
                f=input("Enter fruit to modify:")
                if f not in cart:
                    print("Not in cart")
                    continue
                choice=int(input("Choose 1.add quantity 2.remove quantity:"))
                kg=int(input("Enter kgs:"))
                cur.execute("select quantity,selling_price from fruits where fruit_name=%s",(f,))
                stock,price=cur.fetchone()
                if choice==1:
                    if kg>stock:
                        print("Not enough stock")
                        continue
                    cart[f]+=kg
                    cur.execute("update fruits set quantity=quantity-%s where fruit_name=%s",(kg,f))
                else:
                    if kg>cart[f]:
                        print("Cannot remove more than in cart")
                        continue
                    cart[f]-=kg
                    cur.execute("update fruits set quantity=quantity+%s where fruit_name=%s",(kg,f))
                    if cart[f]==0:
                        del cart[f]
                con.commit()
                print("Cart updated")
            elif option==5:
                data=[]
                for f,kg in cart.items():
                    cur.execute("select selling_price from fruits where fruit_name=%s",(f,))
                    price=cur.fetchone()[0]
                    data.append([f,kg,kg*price])
                print_table(data,["Fruit","Quantity","Price"])
            elif option==6:
                total=0
                cur.execute("select fruit_name,cost_price from fruits")
                cost_data={f:cp for f,cp in cur.fetchall()}
                data=[]
                profit_total=0
                for f,kg in cart.items():
                    cur.execute("select selling_price from fruits where fruit_name=%s",(f,))
                    sp=cur.fetchone()[0]
                    total_price=kg*sp
                    profit=total_price-(cost_data[f]*kg)
                    profit_total+=profit
                    shop_profit+=profit
                    data.append([f,kg,total_price])
                print("\nCustomer Details:")
                print(f"Name: {name}")
                print(f"Mobile: {phone}")
                print(f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                print_table(data,["Fruit","Quantity","Price"])
                print(f"Total Bill: {total_price}")
                print()
                print(f"Total Profit from this customer: {profit_total}\n")
                cur.execute("insert into customers(customer_name,mobile_no,purchase_date) values(%s,%s,%s)",(name,phone,datetime.now()))
                con.commit()
                cart.clear()
                break
            elif option==7:
                break
            print()
    elif login==3:
        break
    print()
cur.close()
con.close()
print("Connection closed successfully")

