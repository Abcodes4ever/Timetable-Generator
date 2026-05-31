import random
import mysql.connector as ms
import tabulate
import webbrowser
import time

mycon=ms.connect(host='localhost',user='root',passwd='root',database='timetables')
cur=mycon.cursor()

def generate():
    print("\n-----Generating a Timetable-----\n")
    n=0
    TT=[]
    classes=[]
    subcopy=[]
    final_TT=[["Days\\Periods",'1','2','3','4','5','6','7','8']] #for tabulate
    days=['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday']
    a=int(input("Enter 1 to Generate, 2 to Reset:"))
    if a==1:
        print("The time table has 8 classes per day.")
        while True:
            cls=str(input("Enter class and section(for SQL table name):"))
            if cls.lower()=='e': #e is for exit
                print("Please enter a different alphabetical or alphanumerical name.")
            elif cls.isalpha():
                    break
            elif cls.isalnum():
                if cls.isnumeric(): #if it contains only numbers user can try again
                    print("Please enter an alphabetical or alphanumerical name, without symbols.")
                    continue
                break
            else:   #if it contains symbols user can try again
                print("Please enter an alphabetical or alphanumerical name, without symbols.")
                continue
    if a==2:
        cls=str(input("Enter timetable name:"))
    print("""\nPlease enter the list as follows(minimum 4 subjects):
\n'C.Sci','Chem','Maths','Phy','Eng','Art','P.E','Music','Dance','Library'
\nKindly follow the same format for the next question.""")
    while True:
        sub=eval(input("\nEnter list of all subjects(type '1' (in quotes) for clearer instructions):"))
        if sub=='1':
            print("""
Instructions:
1.  All the entered subjects MUST be in SINGLE or DOUBLE QUOTES. For example: "Eng" or 'Eng'
2. SEPARATE each subject with a SINGLE COMMA. Example:'Eng','Art'
3. A minimum of 4 subjects must be entered.
\nI, Python, am just a machine, so please be patient with me. Thank you.""")
            continue
        elif len(sub)<4:
            print("\nPlease enter a minimum of 4 subjects.")
            continue
        else:
            break
    sub=list(sub)
    create= f"""create table if not exists {cls}(Days_Periods char(9), One char(20), Two char(20),Three char(20),
Four char(20), Five char(20), Six char(20), Seven char(20), Eight char(20));"""
    cur.execute(create)
    delfrm=f"delete from {cls};" #for resetting
    cur.execute(delfrm)
    while n<6:
        subcopy=list(sub)
        for a in range(8):
              a+=1
              chk=True
              while chk:
                  subject=random.choice(subcopy) #picking a random subject
                  if a>=3:
                      if TT.count(subject)<2:#makes sure the subject doesn't occur more than 2 times in a table
                          TT.append(subject)
                          chk=False
                      else:
                          subcopy.remove(subject)#makes it easier to pick subjects
                          continue
                  else:
                      TT.append(subject)
                      chk=False
        day=days[n]
        n+=1
        classes.append(day)
        classes=classes+TT
        insert= f"""insert into {cls} values('{day}','{classes[1]}','{classes[2]}','{classes[3]}','{classes[4]}','{classes[5]}',
'{classes[6]}','{classes[7]}','{classes[8]}');"""
        cur.execute(insert)
        mycon.commit()
        final_TT.append(classes)
        classes=[]
        TT=[]
    table1 = tabulate.tabulate(final_TT,headers='firstrow',tablefmt='grid')
    print("Here's the",cls,"timetable")
    print(table1)
    ans=input("Would you like to view the timetable in a printable format?(y/n):")
    if ans.lower()=='y':
        view()
    else:
        bridge()

def edit():
    print("\n-----Editing a Timetable-----\n")
    T=[["Day\\Periods",'1','2','3','4','5','6','7','8']]
    LT=[]
    ans=input("Would you like to see the list of all existing timetables?(y/n)")
    if ans.lower()=='y':
        show()
    cls_e=input("Enter timetable name:")
    d=input("Enter day:")
    s=f"select * from {cls_e} where Days_Periods='{d}';"
    cur.execute(s)
    t=cur.fetchone()
    LT=list(t)
    T.append(LT)
    tab=tabulate.tabulate(T,tablefmt='grid') 
    print('\n',tab)
    p=input("\nEnter period no.(in words):")
    c=input("Enter the replacing subject:")
    update= f"update {cls_e} set {p}='{c}' where Days_Periods='{d}';"
    cur.execute(update)
    mycon.commit()
    print("The timetable has been successfully updated.")
    ans=input("Would you like to exit?(y/n) ")
    if ans.lower()=='y':
        ex()
    else:
        bridge()

def show():
    print("Here you go:")
    cur.execute("show tables")
    t=cur.fetchall()
    for i in t:
        print(i)
        
def view():
    print("\n-----Viewing a Timetable-----\n")
    ans=input("Would you like to see the list of all existing timetables?(y/n)")
    if ans.lower()=='y':
        show()
    cls=input("Enter the name of table you'd like to view(type e to exit):")
    if cls.lower()=='e':
        bridge()
    try:
        select=f"select * from {cls};"
        cur.execute(select)
        d=cur.fetchall()
        print("Your timetable has been displayed on the webpage that just popped up.")
    except ms.Error as err:
        print(f"Error: {err}")
        print("Maybe you've entered the wrong table name. Please try again.")
        view()
        
    tab=''
    for i in d:
        data=''
        trs="    <tr>"
        for n in range(9):
            a=i[n]
            rd="       <td>"+a+"</td>"
            data=data+'\n'+rd
        trs=trs+'\n'+data+'\n'+"    </tr>"
        tab=tab+'\n'+trs
    fh=open('timetable.html','w')
    heading=cls.upper()+" Time Table"
    html_content = f"""
<!DOCTYPE html>
<html>
<head>
    <title>Viewing a Time Table</title>
</head>
<body>

<h2>{heading}</h2>

<table border="2" style="width:70%; height:200px;" >
    <tr>
        <th>Days\\Periods</th>
        <th>1</th>
        <th>2</th>
        <th>3</th>
        <th>4</th>
        <th>5</th>
        <th>6</th>
        <th>7</th>
        <th>8</th>
    </tr>
{tab}
</table>

<p>
To print the timetable, press ctrl+P <br><br>
To exit, click the top-right x, to redirect back to the app.
</p>

</body>
</html>

"""
    fh.write(html_content)
    fh.close()
    webbrowser.open('timetable.html')
    intro()
    
def delete():
    print("\n-----Deleting a Timetable-----\n")
    ans=input("Would you like to see the list of all existing timetables?(y/n)")
    if ans.lower()=='y':
        show()
    n=int(input("Enter no. of tables you wish to delete:"))
    for i in range(n):
        cls_d=input("Enter the name of timetable to be deleted(type e to exit):")
        if cls_d.lower()=='e':
            bridge()         
        try:
            d=f"drop table {cls_d};"
            cur.execute(d)
            mycon.commit()
            print("The timetable has been successfully deleted from the database.")
        except ms.Error as err:
            print(f"Error: {err}")
            print("Maybe you've entered the wrong table name. Please try again.")
            delete()
    ans=input("Would you like to exit?(y/n) ")
    if ans.lower()=='y':
        ex()
    else:
        bridge()

def bridge():
        print("\nOkay. Going back to catalogue...")
        intro()

def ex():
    mycon.close()
    print("\nThanks for using Random Timetable generator ver.2.0!")
    print("Have a nice day, bye bye~")
    print("\nExiting in...", end='')
    n=4
    while n >= 0:
       print(n+1, end= ' ')
       time.sleep(1)
       n -= 1
    exit()

def intro():
    print("""\nWould you like to: \n1.Generate/Reset a Timetable \n2.Edit a pre-existing Timetable
3.View a Timetable \n4.Delete a Timetable \n5.Exit""")
    a=int(input("Enter the respective no. of the choice you wish to make:"))
    if a==1:
          generate()
    elif a==2:
        edit()
    elif a==3:
        view()
    elif a==4:
        delete()
    elif a==5:
        ex()
    else:
        print("Invalid option. Please try again.")
        intro()

print("Welcome to the Random Timetable generator ver.2.0")
intro()

#['C.Sci','Chem','Maths','Phy','Eng','Art','P.E','Music','Dance','Library']
#['Archery','Swimming','Cookery','Football','Astronomy','Fine arts','Performing arts']
#removed the reset option in the next draft
#but this is working just fine
#gen done, DO NOT MESS WITH IT AGAIN
#compare the rest with draft 4 and try to remove tkinter
#AFTER THAT LEAVE IT AS IT IS ONCE AND FOR ALL
