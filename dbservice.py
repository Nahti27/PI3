import os
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from faker import Faker
from neo4j import GraphDatabase
from prettytable import PrettyTable

# Загрузка переменных окружения
load_dotenv()

# Получение учетных данных Neo4j из переменных окружения
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USERNAME = os.getenv("NEO4J_USERNAME", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "neo4j12345")
NEO4J_DBNAME = os.getenv("NEO4J_DBNAME", "neo4j")


class Neo4jConnection:
    """Класс для управления подключением и сессией базы данных Neo4j."""
    
    def __init__(self, uri, username, password):
        self._uri = uri
        self._username = username
        self._password = password
        self._driver = None

    def __enter__(self):
        self._driver = GraphDatabase.driver(self._uri, auth=(self._username, self._password))
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        if self._driver:
            self._driver.close()

    def execute_query(self, query, parameters=None):
        with self._driver.session(database=NEO4J_DBNAME) as session:
            result = session.run(query, parameters or {})
            return [record for record in result]


class Employee:
    """Класс, представляющий сущность Employee в базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        query = "MATCH(e:Employee) DETACH DELETE e"
        self.connection.execute_query(query)

    def create(self, emp_id, emp_name, emp_position, phone, salary):
        query = """
        CREATE(:Employee{
            id:$id,
            name:$name,
            position:$position,
            phone:$phone,
            salary:$salary
        })
        """
        self.connection.execute_query(query, {
            "id": emp_id,
            "name": emp_name,
            "position": emp_position,
            "phone": phone,
            "salary": salary
        })

    def get_all(self):
        query = """
        MATCH(e:Employee)
        RETURN e.id AS id, e.name AS name,
               e.position AS position, e.phone AS phone, e.salary AS salary
        """
        return self.connection.execute_query(query)

    def get_last_id(self):
        query = "MATCH(e:Employee) RETURN COALESCE(MAX(e.id), 0) as last_id"
        result = self.connection.execute_query(query)
        return result[0]["last_id"] if result else 0

    def show_all(self):
        employees = self.get_all()
        table = PrettyTable()
        table.field_names = ["ID сотрудника", "Имя сотрудника", "Должность", "Телефон", "Зарплата"]
        for employee in employees:
            table.add_row([
                employee["id"],
                employee["name"],
                employee["position"],
                employee["phone"],
                employee["salary"]
            ])
        print("\nВсе сотрудники:")
        print(table)


class Department:
    """Класс, представляющий сущность Department в базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        query = "MATCH(d:Department) DETACH DELETE d"
        self.connection.execute_query(query)

    def create(self, d_id, d_name, city, employees_count):
        query = """
        CREATE(:Department{
            id:$id,
            name:$name,
            city:$city,
            employees_count:$employees_count
        })
        """
        self.connection.execute_query(query, {
            "id": d_id,
            "name": d_name,
            "city": city,
            "employees_count": employees_count
        })

    def get_all(self):
        query = """
        MATCH(d:Department)
        RETURN d.id AS id, d.name AS name, d.city AS city, d.employees_count AS employees_count
        """
        return self.connection.execute_query(query)

    def get_last_id(self):
        query = "MATCH(d:Department) RETURN COALESCE(MAX(d.id), 0) as last_id"
        result = self.connection.execute_query(query)
        return result[0]["last_id"] if result else 0

    def show_all(self):
        departments = self.get_all()
        table = PrettyTable()
        table.field_names = ["ID департамента", "Название департамента", "Город", "Количество сотрудников"]
        for department in departments:
            table.add_row([
                department["id"],
                department["name"],
                department["city"],
                department["employees_count"]
            ])
        print("\nВсе отделы:")
        print(table)


class Supplier:
    """Класс, представляющий сущность Supplier в базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        query = "MATCH(s:Supplier) DETACH DELETE s"
        self.connection.execute_query(query)

    def create(self, s_id, s_name, inn, rating, city):
        query = """
        CREATE(:Supplier{
            id:$id,
            name:$name,
            inn:$inn,
            rating:$rating,
            city:$city
        })
        """
        self.connection.execute_query(query, {
            "id": s_id,
            "name": s_name,
            "inn": inn,
            "rating": rating,
            "city": city
        })

    def get_all(self):
        query = """
        MATCH(s:Supplier)
        RETURN s.id AS id, s.name AS name, s.inn AS inn, s.rating AS rating, s.city AS city
        """
        return self.connection.execute_query(query)

    def get_last_id(self):
        query = "MATCH(s:Supplier) RETURN COALESCE(MAX(s.id), 0) as last_id"
        result = self.connection.execute_query(query)
        return result[0]["last_id"] if result else 0

    def show_all(self):
        suppliers = self.get_all()
        table = PrettyTable()
        table.field_names = ["ID поставщика", "Название поставщика", "ИНН", "Рейтинг", "Город"]
        for supplier in suppliers:
            stars = "☆" * supplier["rating"]
            table.add_row([
                supplier["id"],
                supplier["name"],
                supplier["inn"],
                stars,
                supplier["city"]
            ])
        print("\nВсе поставщики:")
        print(table)


class Product:
    """Класс, представляющий сущность Product в базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH(n:Product) DETACH DELETE n")

    def create(self, pr_id, name, price, category, stock):
        query = """
        CREATE(:Product{
            id:$id, name:$name, price:$price, category:$category, stock:$stock
        })
        """
        self.connection.execute_query(query, {
            "id": pr_id,
            "name": name,
            "price": price,
            "category": category,
            "stock": stock
        })

    def get_all(self):
        return self.connection.execute_query("""
            MATCH(p:Product) 
            RETURN p.id AS id, p.name AS name, p.price AS price, 
                   p.category AS category, p.stock AS stock
        """)

    def show_all(self):
        table = PrettyTable()
        table.field_names = ["ID", "Товар", "Цена", "Категория", "Остаток"]
        for product in self.get_all():
            table.add_row([
                product["id"], 
                product["name"], 
                f"{product['price']:,}", 
                product["category"], 
                product["stock"]
            ])
        print("\nВсе товары:")
        print(table)


class Customer:
    """Класс, представляющий сущность Customer в базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH(n:Customer) DETACH DELETE n")

    def create(self, cust_id, name, cust_type, discount, city):
        query = """
        CREATE(:Customer{
            id:$id, 
            name:$name, 
            type:$type, 
            discount:$discount, 
            city:$city
        })
        """
        self.connection.execute_query(query, {
            "id": cust_id, 
            "name": name, 
            "type": cust_type, 
            "discount": discount, 
            "city": city
        })

    def get_all(self):
        return self.connection.execute_query("""
            MATCH(c:Customer) 
            RETURN c.id AS id, c.name AS name, c.type AS type, 
                   c.discount AS discount, c.city AS city
        """)

    def show_all(self):
        table = PrettyTable()
        table.field_names = ["ID", "Клиент", "Тип", "Скидка", "Город"]
        for customer in self.get_all():
            disc = f"{customer['discount']}%" if customer["discount"] > 0 else "—"
            table.add_row([
                customer["id"], 
                customer["name"], 
                customer["type"], 
                disc, 
                customer["city"]
            ])
        print("\nВсе клиенты:")
        print(table)


class Order:
    """Класс, представляющий сущность Order в базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH(n:Order) DETACH DELETE n")

    def create(self, ord_id, date, status, total_amount):
        query = """
        CREATE(:Order{
            id:$id, 
            date: date($date), 
            status:$status, 
            total_amount:$total
        })
        """
        self.connection.execute_query(query, {
            "id": ord_id, 
            "date": date, 
            "status": status, 
            "total": total_amount
        })

    def get_all(self):
        return self.connection.execute_query("""
            MATCH(o:Order) 
            RETURN o.id AS id, o.date AS date, o.status AS status, o.total_amount AS total
        """)

    def show_all(self):
        table = PrettyTable()
        table.field_names = ["ID", "Дата", "Статус", "Сумма"]
        for order in self.get_all():
            table.add_row([order["id"], order["date"], order["status"], f"{order['total']:,}"])
        print("\nВсе заказы:")
        print(table)


class WorksIn:
    """Связь работы сотрудника в отделе."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH()-[r:WORKS_IN]->() DELETE r")

    def create(self, emp_id, dep_id, since):
        query = """
        MATCH(e:Employee{id:$eid}), (d:Department{id:$did})
        CREATE (e)-[:WORKS_IN{since: date($since)}]->(d)
        """
        self.connection.execute_query(query, {
            "eid": emp_id, 
            "did": dep_id, 
            "since": since
        })


class Supplies:
    """Связь поставки товара поставщиком."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH()-[r:SUPPLIES]->() DELETE r")

    def create(self, sup_id, prod_id, contract_date):
        query = """
        MATCH(s:Supplier{id:$sid}), (p:Product{id:$pid})
        CREATE (s)-[:SUPPLIES{contract_date: date($contract)}]->(p)
        """
        self.connection.execute_query(query, {
            "sid": sup_id, 
            "pid": prod_id, 
            "contract": contract_date
        })


class Purchases:
    """Связь оформления заказа клиентом."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH()-[r:PURCHASES]->() DELETE r")

    def create(self, cust_id, ord_id, order_date):
        query = """
        MATCH(c:Customer{id:$cid}), (o:Order{id:$oid})
        CREATE (c)-[:PURCHASES{order_date: date($odate)}]->(o)
        """
        self.connection.execute_query(query, {
            "cid": cust_id, 
            "oid": ord_id, 
            "odate": order_date
        })


class Contains:
    """Связь содержания товара в заказе."""
    
    def __init__(self, connection):
        self.connection = connection

    def clear(self):
        self.connection.execute_query("MATCH()-[r:CONTAINS]->() DELETE r")

    def create(self, ord_id, prod_id, quantity, price_at_order):
        query = """
        MATCH(o:Order{id:$oid}), (p:Product{id:$pid})
        CREATE (o)-[:CONTAINS{quantity:$qty, price_at_order:$price}]->(p)
        """
        self.connection.execute_query(query, {
            "oid": ord_id, 
            "pid": prod_id, 
            "qty": quantity, 
            "price": price_at_order
        })


class DatabaseService:
    """Класс сервиса для управления операциями базы данных."""
    
    def __init__(self, connection):
        self.connection = connection
        self.department_model = Department(connection)
        self.employee_model = Employee(connection)
        self.supplier_model = Supplier(connection)
        self.product_model = Product(connection)
        self.customer_model = Customer(connection)
        self.order_model = Order(connection)
        self.works_in_model = WorksIn(connection)
        self.supplies_model = Supplies(connection)
        self.purchases_model = Purchases(connection)
        self.contains_model = Contains(connection)

    def clear_database(self):
        self.department_model.clear()
        self.employee_model.clear()
        self.supplier_model.clear()
        self.product_model.clear()
        self.customer_model.clear()
        self.order_model.clear()
        self.works_in_model.clear()
        self.supplies_model.clear()
        self.purchases_model.clear()
        self.contains_model.clear()
        print("Database cleared")

    def create_sample_data(self):
        # Создание департаментов
        self.department_model.create(1, "Отдел продаж", "Москва", 15)
        self.department_model.create(2, "Склад", "Подмосковье", 8)
        self.department_model.create(3, "Бухгалтерия", "Москва", 5)
        self.department_model.create(4, "Отдел закупок", "Москва", 6)
        self.department_model.create(5, "Маркетинг", "Санкт-Петербург", 10)
        self.department_model.create(6, "IT-отдел", "Москва", 12)
        self.department_model.create(7, "Служба поддержки", "Казань", 20)
        print("Departments created")

        # Создание сотрудников
        employees = [
            (101, 'Иванов А.П.', 'Менеджер', '+79001112233', 85000),
            (102, 'Петрова С.К.', 'Кладовщик', '+79004445566', 55000), 
            (103, 'Сидоров В.И.', 'Бухгалтер', '+79007778899', 70000),
            (104, 'Козлова М.А.', 'Закупщик', '+79001234567', 75000),
            (105, 'Новиков Д.С.', 'Маркетолог', '+79009876543', 80000),
            (106, 'Федорова Е.В.', 'Разработчик', '+79005554433', 120000),
            (107, 'Морозов К.Л.', 'Оператор', '+79002223344', 45000),
            (108, 'Волкова Н.П.', 'Менеджер', '+79006667788', 90000),
            (109, 'Зайцев О.Р.', 'Аналитик', '+79003332211', 95000),
            (110, 'Павлова Т.Ю.', 'Администратор', '+79008889900', 65000), 
        ]
        for emp in employees:
            self.employee_model.create(*emp)
        print("Employees created")

        # Поставщики
        suppliers = [
            (501, 'ООО "Техноснаб"', '7701234567', 5, 'Москва'),
            (502, 'ИП "ПродуктСервис"', '7709876543', 4, 'Подмосковье'),
            (503, 'ООО "МебельТорг"', '7705554433', 5, 'Санкт-Петербург'),
            (504, 'ЗАО "ЭлектроникаПлюс"', '7703332211', 3, 'Москва'),
            (505, 'ООО "ОдеждаОпт"', '7706667788', 4, 'Казань'),
            (506, 'ИП "Канцелярия"', '7708889900', 5, 'Москва'),
            (507, 'ООО "СтройМатериалы"', '7701112233', 4, 'Екатеринбург'),
            (508, 'ООО "БытоваяТехника"', '7704445566', 3, 'Новосибирск'),
        ]
        for sup in suppliers:
            self.supplier_model.create(*sup)
        print("Suppliers created")

        # Товары
        products = [
            ('P001', 'Macbook Pro', 75000, 'Электроника', 50),
            ('P002', 'Мышь беспроводная', 1500, 'Аксессуары', 200),
            ('P003', 'Яблоки свежие', 120, 'Продукты', 500),
            ('P004', 'Офисное кресло', 12000, 'Мебель', 30),
            ('P005', 'Бумага А4', 350, 'Канцелярия', 1000),
            ('P006', 'iPhone X', 45000, 'Электроника', 75),
            ('P007', 'Футболка', 800, 'Одежда', 300),
            ('P008', 'Цемент М500', 450, 'Стройматериалы', 150),
            ('P009', 'Чайник электрический', 2500, 'Бытовая техника', 60),
            ('P010', 'Клавиатура', 3500, 'Аксессуары', 120),
        ]
        for prod in products:
            self.product_model.create(*prod)
        print("Products created")

        # Клиенты
        customers = [
            (201, 'ООО "Вектор"', 'Юр. лицо', 10, 'Москва'),
            (202, 'Смирнов В.В.', 'Физ. лицо', 0, 'Подмосковье'),
            (203, 'ИП "Альфа"', 'ИП', 5, 'Санкт-Петербург'),
            (204, 'ООО "Горизонт"', 'Юр. лицо', 15, 'Москва'),
            (205, 'Кузнецова А.М.', 'Физ. лицо', 0, 'Казань'),
            (206, 'ООО "Техномир"', 'Юр. лицо', 12, 'Екатеринбург'),
            (207, 'Петров И.С.', 'Физ. лицо', 3, 'Новосибирск'),
            (208, 'ООО "СтройИнвест"', 'Юр. лицо', 20, 'Москва'),
        ]
        for cust in customers:
            self.customer_model.create(*cust)
        print("Customers created")

        # Заказы
        orders = [
            (1001, '2024-05-20', 'Выполнен', 76500),
            (1002, '2024-05-21', 'Выполнен', 120),
            (1003, '2024-05-22', 'В обработке', 45000),
            (1004, '2024-05-23', 'Выполнен', 12000),
            (1005, '2024-05-24', 'Отменён', 350),
            (1006, '2024-05-25', 'Выполнен', 90000),
            (1007, '2024-05-26', 'В обработке', 2400),
            (1008, '2024-05-27', 'Выполнен', 1350),
            (1009, '2024-05-28', 'Выполнен', 5000),
            (1010, '2024-05-29', 'В обработке', 180000),
        ]
        for ord_item in orders:
            self.order_model.create(*ord_item)
        print("Orders created")

        # Сотрудники - Департаменты
        works_in_data = [
            (101, 1, '2020-01-15'), (102, 2, '2021-03-10'), (103, 3, '2019-06-01'),
            (104, 4, '2022-02-20'), (105, 5, '2021-09-05'), (106, 6, '2020-11-12'),
            (107, 7, '2023-01-08'), (108, 1, '2019-04-25'), (109, 5, '2022-07-30'),
            (110, 7, '2021-12-01'),
        ]
        for item in works_in_data:
            self.works_in_model.create(*item)

        # Поставщики - Товары
        supplies_data = [
            (501, 'P001', '2023-01-01'), (501, 'P002', '2023-01-01'),
            (502, 'P003', '2023-06-15'), (503, 'P004', '2022-11-20'),
            (506, 'P005', '2023-03-10'), (504, 'P006', '2023-02-28'),
            (505, 'P007', '2022-08-15'), (507, 'P008', '2023-04-05'), 
            (508, 'P009', '2023-05-12'), (504, 'P010', '2023-02-28'),
        ]
        for item in supplies_data:
            self.supplies_model.create(*item)

        # Клиенты - Заказы
        purchases_data = [
            (201, 1001, '2024-05-20'), (202, 1002, '2024-05-21'),
            (203, 1003, '2024-05-22'), (204, 1004, '2024-05-23'),
            (205, 1005, '2024-05-24'), (206, 1006, '2024-05-25'),
            (207, 1007, '2024-05-26'), (208, 1008, '2024-05-27'),
            (201, 1009, '2024-05-28'), (204, 1010, '2024-05-29'),
        ]
        for item in purchases_data: 
            self.purchases_model.create(*item)

        # Заказы → Товары
        contains_data = [
            (1001, 'P001', 1, 75000), (1001, 'P002', 1, 1500),
            (1002, 'P003', 1, 120),  (1003, 'P006', 1, 45000),
            (1004, 'P004', 1, 12000), (1005, 'P005', 1, 350),
            (1006, 'P006', 2, 45000), (1007, 'P007', 3, 800),
            (1008, 'P008', 3, 450), (1009, 'P009', 2, 2500),
            (1010, 'P001', 2, 75000), (1010, 'P010', 5, 3500),
        ]
        for item in contains_data:
            self.contains_model.create(*item)
        print("Созданы связи")

    def show_all_data(self):
        self.employee_model.show_all()
        self.department_model.show_all()
        self.supplier_model.show_all()  
        self.product_model.show_all()
        self.customer_model.show_all()
        self.order_model.show_all()
        print("\n--- Показ всех данных завершён ---")


def random_date(start_year=None, end_year=None, start_date=None, end_date=None):
    """Функция создания случайной даты в формате YYYY-MM-DD."""
    if start_year and end_year:
        start_dt = datetime(start_year, 1, 1)
        end_dt = datetime(end_year, 12, 31)
    elif start_date and end_date:
        start_dt = datetime.strptime(start_date, "%Y-%m-%d")
        end_dt = datetime.strptime(end_date, "%Y-%m-%d")
    else:
        raise ValueError("Provide either years or dates")
    
    random_dt = start_dt + timedelta(days=random.randint(0, (end_dt - start_dt).days))
    return random_dt.strftime("%Y-%m-%d")


class EmployeeGenerator:
    """Генератор случайных сотрудников."""
    
    def __init__(self, connection):
        self.connection = connection
        self.employee = Employee(connection)
        self.fake = Faker("ru_RU")
        self.positions = ['Менеджер', 'Специалист', 'Аналитик', 'Координатор', 'Консультант']

    def generate_employees(self, count: int):
        for i in range(count):
            name = self.fake.first_name_male() if i % 2 == 0 else self.fake.first_name_female()
            surname = self.fake.last_name_male() if i % 2 == 0 else self.fake.last_name_female()
            full_name = f"{surname} {name[0]}."
            position = random.choice(self.positions)
            phone = f"+79{random.randint(100000000, 999999999)}"
            salary = random.randint(40000, 150000)
            last_id = self.employee.get_last_id() + 1 if hasattr(self.employee, 'get_last_id') else 200 + i
            self.employee.create(last_id, full_name, position, phone, salary)


class OrderGenerator:
    """Генератор случайных заказов."""
    
    def __init__(self, connection):
        self.connection = connection
        self.order = Order(connection)
        self.contains = Contains(connection)
        self.purchases = Purchases(connection)

    def generate_orders(self, count: int):
        customers = [r["id"] for r in self.connection.execute_query("MATCH(c:Customer) RETURN c.id AS id")]
        products = [r["id"] for r in self.connection.execute_query("MATCH(p:Product) RETURN p.id AS id")]
        
        for i in range(count):
            ord_id = 2000 + i
            order_date = random_date(start_date="2024-06-01", end_date="2024-08-31")
            status = random.choice(['Выполнен', 'В обработке', 'Отменён'])
            total = random.randint(500, 200000)
            self.order.create(ord_id, order_date, status, total)
            
            cust_id = random.choice(customers)
            self.purchases.create(cust_id, ord_id, order_date)
            
            items_count = random.randint(1, 3)
            selected_products = random.sample(products, min(items_count, len(products)))
            for prod_id in selected_products:
                qty = random.randint(1, 5)
                price = random.randint(100, 50000)
                self.contains.create(ord_id, prod_id, qty, price)