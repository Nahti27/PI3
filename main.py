from dbservice import *
from queryservice import *

def main():
    try:
        # Подключение к Neo4j
        with Neo4jConnection(NEO4J_URI, NEO4J_USERNAME, NEO4J_PASSWORD) as connection:
            # Инициализация сервисов и генераторов
            db_service = DatabaseService(connection)
            emp_generator = EmployeeGenerator(connection)
            ord_generator = OrderGenerator(connection)

            # Очистка и заполнение БД
            db_service.clear_database()
            db_service.create_sample_data()

            # Генерация дополнительных (случайных) users и orders
            emp_generator.generate_employees(5)
            ord_generator.generate_orders(10)

            # Просмотр всех данных в табличном формате
            db_service.show_all_data()

            # #Выполнение запросов
            query_service = QueryService(connection)
            query_service.show_employees_sl_80()
            query_service.show_electronic()
            query_service.show_order_complete()
            query_service.show_supplier_5()
            query_service.show_depart_count()
            query_service.show_customers_max_discount()
            query_service.show_total_orders_by_customer()
            query_service.show_products_ordered_multiple()
            query_service.show_employees_moscow()
            query_service.show_supplier_to_customer_path()


    except Exception as e:
        print(f"Произошла ошибка: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()