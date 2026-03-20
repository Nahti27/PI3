from prettytable import PrettyTable


class QueryService:
    """Сервис для выполнения заданных запросов к базе данных."""
    
    def __init__(self, connection):
        self.connection = connection

    def run_query(self, query, params=None):
        return self.connection.execute_query(query, params)

    def show_employees_sl_80(self):
        """Запрос 1: Сотрудники с зарплатой > 80 000"""
        query = """
        MATCH (e:Employee)
        WHERE e.salary > 80000
        RETURN e.name AS name, e.position AS position, e.salary AS salary
        ORDER BY e.salary DESC;
        """
        results = self.run_query(query)
        table = PrettyTable()
        table.field_names = ["Имя", "Должность", "Зарплата"]
        if results:
            for record in results:
                table.add_row([record["name"], record["position"], f"{record['salary']:,}"])
        else:
            table.add_row(["—", "—", "—"])
            print("   (Нет сотрудников с зарплатой > 80 000)")
        print("\n1. Сотрудники с зарплатой > 80 000:")
        print(table)

    def show_electronic(self):
        """Запрос 2: Товары категории Электроника"""
        query = """
        MATCH (p:Product)
        WHERE p.category = 'Электроника'
        RETURN p.name AS name, p.price AS price, p.stock AS stock;
        """
        results = self.run_query(query)
        table = PrettyTable()
        table.field_names = ["Название", "Цена", "Количество на складе"]
        if results:
            for record in results:
                table.add_row([record["name"], f"{record['price']:,}", record["stock"]])
        else:
            table.add_row(["—", "—", "—"])
        print("\n2. Товары категории «Электроника»:")
        print(table)

    def show_order_complete(self):
        """Запрос 3: Выполненные заказы"""
        query = """
        MATCH (o:Order)
        WHERE o.status = 'Выполнен'
        RETURN o.id AS id, o.date AS date, o.total_amount AS total_amount;
        """
        results = self.run_query(query)
        table = PrettyTable()
        table.field_names = ["ID", "Дата", "Итоговая цена"]
        if results:
            for record in results:
                table.add_row([record["id"], record["date"], f"{record['total_amount']:,}"])
        else:
            table.add_row(["—", "—", "—"])
        print("\n3. Выполненные заказы:")
        print(table)

    def show_supplier_5(self):
        """Запрос 4: Поставщики с рейтингом 5"""
        query = """
        MATCH (s:Supplier)-[:SUPPLIES]->(p:Product)
        WHERE s.rating = 5
        RETURN s.name AS supplier, p.name AS product, p.price AS price
        ORDER BY supplier;
        """
        results = self.run_query(query)
        table = PrettyTable()
        table.field_names = ["Поставщик", "Продукт", "Цена"]
        if results:
            for record in results:
                table.add_row([record["supplier"], record["product"], f"{record['price']:,}"])
        else:
            table.add_row(["—", "—", "—"])
        print("\n4. Поставщики с рейтингом 5 и их товары:")
        print(table)

    def show_depart_count(self):
        """Запрос 5: Отделы и количество сотрудников"""
        query = """
        MATCH (d:Department)<-[:WORKS_IN]-(e:Employee)
        RETURN d.name AS department, count(e) AS employees_count
        ORDER BY employees_count DESC;
        """
        results = self.run_query(query)
        table = PrettyTable()
        table.field_names = ["Отдел", "Количество сотрудников"]
        if results:
            for record in results:
                table.add_row([record["department"], record["employees_count"]])
        else:
            table.add_row(["—", "—"])
        print("\n5. Отделы и количество сотрудников:")
        print(table)

    def show_customers_max_discount(self):
        """Запрос 6: Клиенты с максимальной скидкой"""
        query = """
        MATCH (c:Customer)
        RETURN c.name AS name, c.discount AS discount, c.type AS type
        ORDER BY c.discount DESC
        LIMIT 5;
        """
        results = self.connection.execute_query(query)
        table = PrettyTable()
        table.field_names = ["Клиент", "Скидка", "Тип"]
        if results:
            for record in results:
                disc = f"{record['discount']}%" if record['discount'] > 0 else "—"
                table.add_row([record['name'], disc, record['type']])
        else:
            table.add_row(["—", "—", "—"])
        print("\n6. Клиенты с максимальной скидкой:")
        print(table)

    def show_total_orders_by_customer(self):
        """Запрос 7: Общая сумма заказов по клиентам"""
        query = """
        MATCH (c:Customer)-[:PURCHASES]->(o:Order)
        WITH c.name AS customer, sum(o.total_amount) AS total_spent
        RETURN customer, total_spent
        ORDER BY total_spent DESC;
        """
        results = self.connection.execute_query(query)
        table = PrettyTable()
        table.field_names = ["Клиент", "Общая сумма"]
        if results:
            for record in results:
                table.add_row([record['customer'], f"{record['total_spent']:,}"])
        else:
            table.add_row(["—", "—"])
        print("\n7. Общая сумма заказов по клиентам:")
        print(table)

    def show_products_ordered_multiple(self):
        """Запрос 8: Товары, заказанные более 2 раз"""
        query = """
        MATCH (p:Product)<-[:CONTAINS]-(o:Order)
        WITH p.name AS product, count(o) AS order_count
        WHERE order_count > 2
        RETURN product, order_count
        ORDER BY order_count DESC;
        """
        results = self.connection.execute_query(query)
        table = PrettyTable()
        table.field_names = ["Товар", "Количество заказов"]
        if results:
            for record in results:
                table.add_row([record['product'], record['order_count']])
        else:
            table.add_row(["—", "—"])
            print("   (Нет товаров, заказанных более 2 раз)")
        print("\n8. Товары, заказанные более 2 раз:")
        print(table)

    def show_employees_moscow(self):
        """Запрос 9: Сотрудники в отделах Москвы"""
        query = """
        MATCH (e:Employee)-[:WORKS_IN]->(d:Department)
        WHERE d.city = 'Москва'
        RETURN e.name AS employee, e.position AS position, d.name AS department;
        """
        results = self.connection.execute_query(query)
        table = PrettyTable()
        table.field_names = ["Сотрудник", "Должность", "Отдел"]
        if results:
            for record in results:
                table.add_row([record['employee'], record['position'], record['department']])
        else:
            table.add_row(["—", "—", "—"])
            print("   (Нет сотрудников в отделах Москвы)")
        print("\n9. Сотрудники в отделах Москвы:")
        print(table)

    def show_supplier_to_customer_path(self):
        """Запрос 10: Путь от поставщика к клиенту"""
        query = """
        MATCH path = (s:Supplier)-[:SUPPLIES]->(p:Product)<-[:CONTAINS]-(o:Order)<-[:PURCHASES]-(c:Customer)
        RETURN s.name AS supplier, p.name AS product, c.name AS customer, o.total_amount AS amount
        LIMIT 10;
        """
        results = self.connection.execute_query(query)
        table = PrettyTable()
        table.field_names = ["Поставщик", "Товар", "Клиент", "Сумма"]
        if results:
            for record in results:
                table.add_row([record['supplier'], record['product'], record['customer'], f"{record['amount']:,}"])
        else:
            table.add_row(["—", "—", "—", "—"])
            print("   (Нет связей между поставщиками и клиентами)")
        print("\n10. Путь от поставщика к клиенту:")
        print(table)
