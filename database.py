import psycopg2
from psycopg2.extras import RealDictCursor
import traceback
from config import Config


class Database:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.connection = None
        return cls._instance

    def connect(self):
        try:
            if self.connection is None or self.connection.closed:
                print("🔄 Устанавливаю подключение к базе данных...")
                self.connection = psycopg2.connect(
                    **Config.get_db_config(), cursor_factory=RealDictCursor
                )
                print("✅ Подключение к базе данных установлено")
            return self.connection
        except Exception as e:
            print(f"❌ Ошибка подключения к БД: {e}")
            print(f"Параметры подключения: {Config.get_db_config()}")
            raise

    def disconnect(self):
        if self.connection and not self.connection.closed:
            self.connection.close()
            self.connection = None
            print("🔌 Подключение к базе данных закрыто")

    def execute_query(self, query, params=None, fetch=False, commit=True):
        conn = None
        cursor = None

        try:
            conn = self.connect()
            cursor = conn.cursor()

            print(f"📝 Выполняю запрос: {query[:100]}...")
            if params:
                print(f"📋 Параметры: {params}")

            cursor.execute(query, params)

            if fetch:
                result = cursor.fetchall()
                print(f"📊 Получено {len(result)} записей")
            else:
                result = cursor.rowcount
                print(f"📊 Затронуто {result} строк")

            if commit:
                conn.commit()
                print("✅ Изменения сохранены")

            return result

        except Exception as e:
            if conn:
                conn.rollback()
            print(f"❌ Ошибка выполнения запроса: {e}")
            print(f"Запрос: {query}")
            print(f"Параметры: {params}")
            traceback.print_exc()
            raise

        finally:
            if cursor:
                cursor.close()

    def test_connection(self):
        """Тестовый запрос для проверки подключения"""
        try:
            result = self.execute_query("SELECT version();", fetch=True)
            print(
                f"✅ Тест подключения успешен. Версия PostgreSQL: {result[0]['version']}"
            )
            return True
        except Exception as e:
            print(f"❌ Тест подключения не пройден: {e}")
            return False

    def get_drivers(self, active_only=True):
        query = """
        SELECT d.*, b.bus_number,
               COALESCE(b.bus_number, 'Не назначен') as bus_info
        FROM drivers d
        LEFT JOIN buses b ON d.bus_id = b.bus_id
        """
        if active_only:
            query += " WHERE d.is_active = TRUE"
        query += " ORDER BY d.full_name"

        return self.execute_query(query, fetch=True)

    def get_buses(self, active_only=True):
        query = """
        SELECT 
            b.bus_id,
            b.bus_number,
            b.is_active,
            bt.type_id,
            bt.type_name,
            bt.capacity,
            r.route_id,
            r.route_number,
            COALESCE(r.route_number, 'Не назначен') as route_info,
            d.full_name as driver_name,
            d.driver_id
        FROM buses b
        INNER JOIN bus_types bt ON b.type_id = bt.type_id
        LEFT JOIN routes r ON b.route_id = r.route_id
        LEFT JOIN drivers d ON b.bus_id = d.bus_id AND d.is_active = TRUE
        """
        if active_only:
            query += " WHERE b.is_active = TRUE"
        query += " ORDER BY b.bus_number"

        return self.execute_query(query, fetch=True)

    def get_routes(self):
        query = """
        SELECT r.*, 
               COUNT(b.bus_id) as buses_count,
               STRING_AGG(b.bus_number, ', ') as bus_numbers
        FROM routes r
        LEFT JOIN buses b ON r.route_id = b.route_id AND b.is_active = TRUE
        GROUP BY r.route_id, r.route_number, r.start_time, 
                 r.end_time, r.interval_minutes, r.distance_km
        ORDER BY r.route_number
        """
        return self.execute_query(query, fetch=True)

    def get_bus_types(self):
        query = "SELECT * FROM bus_types ORDER BY type_name"
        return self.execute_query(query, fetch=True)

    def get_available_buses(self):
        """Получить автобусы без водителей"""
        query = """
        SELECT bus_id, bus_number 
        FROM buses 
        WHERE is_active = TRUE 
        AND bus_id NOT IN (
            SELECT bus_id FROM drivers 
            WHERE bus_id IS NOT NULL AND is_active = TRUE
        )
        ORDER BY bus_number
        """
        return self.execute_query(query, fetch=True)

    def get_available_routes(self):
        """Получить все маршруты"""
        query = "SELECT route_id, route_number FROM routes ORDER BY route_number"
        return self.execute_query(query, fetch=True)
