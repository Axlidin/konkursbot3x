from typing import Union

import asyncpg
from asyncpg import Connection
from asyncpg.pool import Pool
# database.py
class Database:
    def __init__(self, config):
        self.config = config
        self.pool: Union[Pool, None] = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(
            user=self.config.db_user,
            password=self.config.db_pass,
            host=self.config.db_host,
            database=self.config.db_name,
            port=int(self.config.db_port)
        )

    async def close(self):
        if self.pool:
            await self.pool.close()
    async def execute(
            self,
            command,
            *args,
            fetch: bool = False,
            fetchval: bool = False,
            fetchrow: bool = False,
            execute: bool = False,
    ):
        async with self.pool.acquire() as connection:
            connection: Connection
            async with connection.transaction():
                if fetch:
                    result = await connection.fetch(command, *args)
                elif fetchval:
                    result = await connection.fetchval(command, *args)
                elif fetchrow:
                    result = await connection.fetchrow(command, *args)
                elif execute:
                    result = await connection.execute(command, *args)
            return result

        ###########superadmin

    async def create_table_konkursbot_admin(self):
        sql = """
             CREATE TABLE IF NOT EXISTS konkursbot_admin (
             id SERIAL PRIMARY KEY,
             superadmin_fio varchar(255) NOT NULL,
             telegram_id BIGINT NOT NULL UNIQUE
             );
             """
        await self.execute(sql, execute=True)

    @staticmethod
    def format_args(sql, parameters: dict):
        sql += " AND ".join(
            [f"{item} = ${num}" for num, item in enumerate(parameters.keys(), start=1)]
        )
        return sql, tuple(parameters.values())

    async def add_konkursbot_admin(self, superadmin_fio, telegram_id):
        sql = ("INSERT INTO konkursbot_admin (superadmin_fio, telegram_id)"
               " VALUES($1, $2) returning *")
        return await self.execute(sql, superadmin_fio, telegram_id,
                                  fetchrow=True)

    ##id orqali admin ochirish
    async def delete_konkursbot_admin_tg(self, tg_id):
        sql = "DELETE FROM konkursbot_admin WHERE telegram_id=$1"
        await self.execute(sql, tg_id, execute=True)

    async def select_all_superadmins(self):
        sql = "SELECT * FROM konkursbot_admin"
        return await self.execute(sql, fetch=True)

    async def select_konkursbot_admin(self, **kwargs):
        sql = "SELECT * FROM konkursbot_admin WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    ##fio bo'yicha superadmin id olish
    async def select_konkursbot_admin_by_fio(self, superadmin_fio):
        sql = "SELECT id FROM konkursbot_admin WHERE superadmin_fio=$1"
        return await self.execute(sql, superadmin_fio, fetchval=True)

    async def count_konkursbot_admin(self):
        sql = "SELECT COUNT(*) FROM konkursbot_admin"
        return await self.execute(sql, fetchval=True)

    async def delete_konkursbot_admin(self):
        await self.execute("DELETE FROM konkursbot_admin WHERE TRUE", execute=True)

    async def drop_konkursbot_admin(self):
        await self.execute("DROP TABLE konkursbot_admin", execute=True)

        ##id orqali admin ochirish

    async def delete_konkursbot_admin(self, tg_id):
        sql = "DELETE FROM konkursbot_admin WHERE telegram_id=$1"
        await self.execute(sql, tg_id, execute=True)

    async def see_konkursbot_admin(self, tg_id):
        sql = "SELECT telegram_id FROM konkursbot_admin WHERE telegram_id=$1"
        return await self.execute(sql, tg_id, fetchval=True)

    async def getnamekonkursbot_admin(self, fio):
        sql = "SELECT telegram_id FROM konkursbot_admin WHERE superadmin_fio=$1"
        return await self.execute(sql, fio, fetchval=True)

    async def getkonkursbot_admin_by_tgid(self, tg_id):
        sql = "SELECT * FROM konkursbot_admin WHERE telegram_id=$1"
        return await self.execute(sql, tg_id, fetchrow=True)

    async def check_konkursbot_admin_exists(self, tg_id: int) -> bool:
        sql = "SELECT EXISTS(SELECT 1 FROM konkursbot_admin WHERE telegram_id = $1)"
        return await self.execute(sql, tg_id, fetchval=True)
    ####konkursbot_users
    ####referalllar
    async def create_table_konkursbot_users(self):
        sql = """
           CREATE TABLE IF NOT EXISTS konkursbot_users (
               id SERIAL PRIMARY KEY,
               full_name TEXT,
               username TEXT,
               telegram_id BIGINT NOT NULL UNIQUE
           );
        """
        await self.execute(sql, execute=True)

    ###referal id
    async def add_konkursbot_user(self, full_name, username, telegram_id):
        sql = "INSERT INTO konkursbot_users (full_name, username, telegram_id) VALUES($1, $2, $3) returning *"
        return await self.execute(sql, full_name, username, telegram_id, fetchrow=True)

    async def select_all_users(self):
        sql = "SELECT * FROM konkursbot_users"
        return await self.execute(sql, fetch=True)

    async def select_user(self, **kwargs):
        sql = "SELECT * FROM konkursbot_users WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def count_users(self):
        sql = "SELECT COUNT(*) FROM konkursbot_users"
        return await self.execute(sql, fetchval=True)

    async def delete_users(self):
        await self.execute("DELETE FROM konkursbot_users WHERE TRUE", execute=True)

    async def drop_users(self):
        await self.execute("DROP TABLE konkursbot_users", execute=True)

    async def see_users(self, tg_id):
        sql = "SELECT * FROM konkursbot_users WHERE telegram_id=$1"
        return await self.execute(sql, tg_id, fetchrow=True)

        ##########channels

    async def create_table_konkursbot_kanallari(self):
        sql = """
              CREATE TABLE IF NOT EXISTS konkursbot_kanallari (
              id SERIAL PRIMARY KEY,
              channel_url varchar(300) NUll,
              channel_id BIGINT NULL UNIQUE,   
              telegram_id BIGINT NOT NULL
              );
              """
        await self.execute(sql, execute=True)

    async def add_channel(self, channel_url, channel_id, telegram_id):
        sql = ("INSERT INTO konkursbot_kanallari (channel_url, channel_id, telegram_id) "
               "VALUES($1, $2, $3) returning *")
        return await self.execute(sql, channel_url, channel_id, telegram_id, fetchrow=True)

    async def select_all_konkursbot_kanallari(self):
        sql = "SELECT * FROM konkursbot_kanallari"
        return await self.execute(sql, fetch=True)

    async def get_channels_info(self):
        sql = "SELECT * FROM konkursbot_kanallari"
        return await self.execute(sql, fetch=True)

    async def get_channels_url(self):
        sql = "SELECT channel_url FROM konkursbot_kanallari"
        return await self.execute(sql, fetch=True)

    async def get_channels_id(self):
        sql = "SELECT channel_id FROM konkursbot_kanallari"
        return await self.execute(sql, fetch=True)

    async def select_channel(self, **kwargs):
        sql = "SELECT * FROM konkursbot_kanallari WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def count_konkursbot_kanallari(self):
        sql = "SELECT COUNT(*) FROM konkursbot_kanallari"
        return await self.execute(sql, fetchval=True)

    async def delete_konkursbot_kanallari(self):
        await self.execute("DELETE FROM konkursbot_kanallari WHERE TRUE", fetchrow=True)

    async def del_channel_id(self, channel_id):
        sql = "DELETE FROM konkursbot_kanallari WHERE channel_id=$1"
        return await self.execute(sql, channel_id, execute=True)


    ##delete by channel_url
    async def del_channel_url(self, channel_url):
        sql = "DELETE FROM konkursbot_kanallari WHERE channel_url=$1"
        return await self.execute(sql, channel_url, execute=True)

    async def drop_konkursbot_kanallari(self):
        await self.execute("DROP TABLE konkursbot_kanallari", execute=True)

    async def see_konkursbot_kanallari_user(self, tg_id):
        sql = "SELECT * FROM konkursbot_kanallari WHERE telegram_id=$1"
        return await self.execute(sql, tg_id, fetch=True)

    async def update_channel_name(self, channel_id, new_name):
        sql = "UPDATE konkursbot_kanallari SET channel_name=$1 WHERE channel_id=$2"
        return await self.execute(sql, new_name, channel_id, execute=True)

####bots and insta
    async def create_table_konkursbot_urls(self):
        sql = """
              CREATE TABLE IF NOT EXISTS konkursbot_urls (
              id SERIAL PRIMARY KEY,
              channel_url varchar(300) NOT NULL UNIQUE,
              telegram_id BIGINT NOT NULL
              );
              """
        await self.execute(sql, execute=True)

    async def add_konkursbot_urls(self, channel_url, telegram_id):
        sql = "INSERT INTO konkursbot_urls (channel_url, telegram_id) VALUES($1, $2) returning *"
        return await self.execute(sql, channel_url, telegram_id, fetchrow=True)

    async def select_all_konkursbot_urls(self):
        sql = "SELECT * FROM konkursbot_urls"
        return await self.execute(sql, fetch=True)

    async def get_kuynavo_bot_url(self):
        sql = "SELECT channel_url FROM konkursbot_urls"
        return await self.execute(sql, fetch=True)

    async def select_konkursbot_urls(self, **kwargs):
        sql = "SELECT * FROM konkursbot_urls WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def count_konkursbot_urls(self):
        sql = "SELECT COUNT(*) FROM konkursbot_urls"
        return await self.execute(sql, fetchval=True)

    async def delete_konkursbot_urls(self):
        await self.execute("DELETE FROM konkursbot_urls WHERE TRUE", fetchrow=True)

    async def del_konkursbot_urls_id(self, url):
        sql = "DELETE FROM konkursbot_urls WHERE channel_url=$1"
        return await self.execute(sql, url, execute=True)

    async def drop_konkursbot_urls(self):
        await self.execute("DROP TABLE konkursbot_urls", execute=True)

    async def see_konkursbot_urls_user(self, tg_id):
        sql = "SELECT * FROM konkursbot_urls WHERE telegram_id=$1"
        return await self.execute(sql, tg_id, fetch=True)

    async def delete_konkurs_by_id(self, konkurs_id: int):
        sql = "DELETE FROM kokurslar_table WHERE id = $1;"
        await self.execute(sql, konkurs_id, execute=True)

   ####konkurs
    async def create_table_kokurslar_table(self):
        sql = """
              CREATE TABLE IF NOT EXISTS kokurslar_table (
                  id SERIAL PRIMARY KEY,
                  channel_url VARCHAR(300) NOT NULL UNIQUE,
                  count_permission INT DEFAULT 0,
                  telegram_id BIGINT NOT NULL,
                  image TEXT,
                  title TEXT,
                  maqsad TEXT, 
                  description TEXT
              );
              """
        await self.execute(sql, execute=True)

    async def add_kokurslar_table(self, channel_url, count_permission, telegram_id, image=None, title=None,
                                  description=None, maqsad=None):
        sql = """
            INSERT INTO kokurslar_table 
            (channel_url, count_permission, telegram_id, image, title, description, maqsad) 
            VALUES ($1, $2, $3, $4, $5, $6, $7)
            RETURNING *
        """
        return await self.execute(sql, channel_url, count_permission, telegram_id, image, title, description, maqsad,
                                  fetchrow=True)

    async def count_permission(self, id):
        sql = "SELECT count_permission FROM kokurslar_table WHERE id=$1"
        return await self.execute(sql, id, fetchval=True)

    async def select_all_kokurslar_table(self):
        sql = "SELECT * FROM kokurslar_table"
        return await self.execute(sql, fetch=True)

    async def select_one_konkurs(self):
        sql = "SELECT * FROM kokurslar_table LIMIT 1"
        return await self.execute(sql, fetchrow=True)

    async def get_kokurslar_table(self):
        sql = "SELECT channel_url FROM kokurslar_table"
        return await self.execute(sql, fetchval=True)

    async def see_kokurslar_table_user(self, tg_id):
        sql = "SELECT * FROM kokurslar_table WHERE telegram_id=$1"
        return await self.execute(sql, tg_id, fetch=True)

    async def select_kokurslar_table(self, **kwargs):
        sql = "SELECT * FROM kokurslar_table WHERE "
        sql, parameters = self.format_args(sql, parameters=kwargs)
        return await self.execute(sql, *parameters, fetchrow=True)

    async def count_kokurslar_table(self):
        sql = "SELECT COUNT(*) FROM kokurslar_table"
        return await self.execute(sql, fetchval=True)

    async def update_kokurslar_table(self, id, **kwargs):
        fields = ", ".join([f"{key} = ${i + 2}" for i, key in enumerate(kwargs)])
        values = list(kwargs.values())
        sql = f"UPDATE kokurslar_table SET {fields} WHERE id = $1 RETURNING *"
        return await self.execute(sql, id, *values, fetchrow=True)

    async def delete_kokurslar_table(self):
        await self.execute("DELETE FROM kokurslar_table WHERE TRUE", execute=True)

    async def del_kokurslar_table_id(self, id):
        sql = "DELETE FROM kokurslar_table WHERE id=$1"
        return await self.execute(sql, id, execute=True)

    async def drop_kokurslar_table(self):
        await self.execute("DROP TABLE kokurslar_table", execute=True)

    ######referals
    async def create_table_konkurs_user_referrals(self):
        sql = """
               CREATE TABLE IF NOT EXISTS konkurs_user_referrals (
                   id SERIAL PRIMARY KEY,
                   konkurs_id INT REFERENCES kokurslar_table(id) ON DELETE CASCADE,
                   user_id BIGINT REFERENCES konkursbot_users(telegram_id) ON DELETE CASCADE,
                   referal_id BIGINT,
                   balance BIGINT DEFAULT 0,
                   UNIQUE(konkurs_id, user_id)
               );
           """
        await self.execute(sql, execute=True)

    async def get_user_balances_ordered(self, konkurs_id: int):
        sql = """
            SELECT 
                u.username,
                u.full_name,
                COALESCE(SUM(r.balance), 0) AS total_balance
            FROM konkursbot_users u
            LEFT JOIN konkurs_user_referrals r 
                ON r.referal_id = u.telegram_id AND r.konkurs_id = $1
            GROUP BY u.username, u.full_name
            ORDER BY total_balance DESC
            LIMIT 20;
        """
        return await self.execute(sql, konkurs_id, fetch=True)

    async def get_user_max_balances_ordered(self, konkurs_id: int):
        sql = """
            SELECT 
                u.username,
                u.full_name,
                r.referal_id,
                MAX(r.balance) AS max_balance
            FROM 
                konkurs_user_referrals r
            JOIN 
                konkursbot_users u ON u.telegram_id = r.referal_id
            WHERE 
                r.konkurs_id = $1
                AND r.referal_id IS NOT NULL
            GROUP BY 
                u.username, u.full_name, r.referal_id
            ORDER BY 
                max_balance DESC
            LIMIT 20;
        """
        return await self.execute(sql, konkurs_id, fetch=True)

    async def insert_konkurs_user_referral(self, konkurs_id: int, user_id: int, referal_id: int = None):
        sql = """
               INSERT INTO konkurs_user_referrals (konkurs_id, user_id, referal_id)
               VALUES ($1, $2, $3)
               ON CONFLICT (konkurs_id, user_id) DO NOTHING;
           """
        await self.execute(sql, konkurs_id, user_id, referal_id, execute=True)

    async def get_all_konkurs_user_referrals(self):
        sql = "SELECT * FROM konkurs_user_referrals;"
        return await self.execute(sql, fetch=True)

    async def get_referrals_by_konkurs(self, konkurs_id: int):
        sql = "SELECT * FROM konkurs_user_referrals WHERE konkurs_id = $1;"
        return await self.execute(sql, konkurs_id, fetch=True)

    async def get_referral(self, konkurs_id: int, user_id: int):
        sql = "SELECT * FROM konkurs_user_referrals WHERE konkurs_id = $1 AND user_id = $2;"
        return await self.execute(sql, konkurs_id, user_id, fetchrow=True)

    async def update_user_balance(self, konkurs_id: int, user_id: int, amount: int):
        sql = """
            UPDATE konkurs_user_referrals
            SET balance = balance + $1
            WHERE konkurs_id = $2 AND user_id = $3;
        """
        await self.execute(sql, amount, konkurs_id, user_id, execute=True)

    async def update_referal_id(self, konkurs_id: int, user_id: int, new_referal_id: int):
        sql = """
            UPDATE konkurs_user_referrals
            SET referal_id = $1
            WHERE konkurs_id = $2 AND user_id = $3;
        """
        await self.execute(sql, new_referal_id, konkurs_id, user_id, execute=True)
    #get only balance by user_id and konkurs_id
    async def get_user_balance(self, konkurs_id: int, user_id: int):
        sql = "SELECT balance FROM konkurs_user_referrals WHERE konkurs_id = $1 AND referal_id = $2;"
        return await self.execute(sql, konkurs_id, user_id, fetchval=True)

    ##get user balance
    async def get_user_balanceby(self, referal_id: int):
        sql = "SELECT balance FROM konkurs_user_referrals WHERE referal_id = $1;"
        return await self.execute(sql, referal_id, fetchval=True)

    async def delete_referral(self, konkurs_id: int, user_id: int):
        sql = "DELETE FROM konkurs_user_referrals WHERE konkurs_id = $1 AND user_id = $2;"
        await self.execute(sql, konkurs_id, user_id, execute=True)

    async def delete_all_referrals(self):
        sql = "DELETE FROM konkurs_user_referrals WHERE TRUE;"
        await self.execute(sql, execute=True)

    async def count_referrals_for_user(self, konkurs_id: int, referal_id: int):
        sql = """
            SELECT COUNT(*) FROM konkurs_user_referrals
            WHERE konkurs_id = $1 AND referal_id = $2;
        """
        return await self.execute(sql, konkurs_id, referal_id, fetchval=True)
    #check_user_in_konkurs
    async def check_user_in_konkurs(self, konkurs_id: int, user_id: int):
        sql = "SELECT * FROM konkurs_user_referrals WHERE konkurs_id = $1 AND user_id = $2;"
        return await self.execute(sql, konkurs_id, user_id, fetchrow=True)

    ## Referalga ball berish (agar mavjud bo‘lsa) increment_user_balance
    # async def increment_user_balance(self, konkurs_id: int, user_id: int, amount: int):
    #     sql = """
    #         UPDATE konkurs_user_referrals
    #         SET balance = balance + $1
    #         WHERE konkurs_id = $2 AND user_id = $3;
    #     """
    #     await self.execute(sql, amount, konkurs_id, user_id, execute=True)

    async def increment_user_balance(self, konkurs_id: int, referal_id: int, amount: int):
        sql = """
            UPDATE konkurs_user_referrals
            SET balance = balance + $1
            WHERE konkurs_id = $2 AND referal_id = $3;
        """
        await self.execute(sql, amount, konkurs_id, referal_id, execute=True)

    #######yopiq kanal uchun
    ###########
    async def create_table_konkursbot_joinedrequest(self):
        sql = """
           CREATE TABLE IF NOT EXISTS konkursbot_joinedrequest (
               id SERIAL PRIMARY KEY,
               user_id BIGINT NOT NULL,
               channel_id BIGINT NOT NULL REFERENCES konkursbot_kanallari(channel_id) ON DELETE CASCADE,
               join_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
               UNIQUE(user_id, channel_id)
           );
           """
        await self.execute(sql, execute=True)

    async def add_joined_request(self, user_id, channel_id):
        sql = """
           INSERT INTO konkursbot_joinedrequest (user_id, channel_id)
           VALUES ($1, $2)
           ON CONFLICT (user_id, channel_id) DO NOTHING
           RETURNING *;
           """
        return await self.execute(sql, user_id, channel_id, fetchrow=True)

    async def delete(self, user_id, channel_id):
        sql = """
           DELETE FROM konkursbot_joinedrequest
           WHERE user_id = $1 AND channel_id = $2
           RETURNING *;
           """
        return await self.execute(sql, user_id, channel_id, fetchrow=True)

    async def drop_konkursbot_joinedrequest(self):
        sql = "DROP TABLE IF EXISTS konkursbot_joinedrequest"
        await self.execute(sql, execute=True)

    async def check_user_channels(self, user_id, channel_id):
        sql = "SELECT * FROM konkursbot_joinedrequest WHERE user_id=$1 AND channel_id=$2"
        result = await self.execute(sql, user_id, channel_id, fetchrow=True)
        return bool(result)
    ###komkurs gift
    async def create_table_konkurs_presents(self):
        sql = """
            CREATE TABLE IF NOT EXISTS konkurs_presents (
                id SERIAL PRIMARY KEY,
                konkurs_id INT REFERENCES kokurslar_table(id) ON DELETE CASCADE,
                gift TEXT NOT NULL
            );
        """
        await self.execute(sql, execute=True)

    async def add_konkurs_present(self, konkurs_id, gift):
        sql = """
            INSERT INTO konkurs_presents (konkurs_id, gift)
            VALUES ($1, $2)
            RETURNING *
        """
        return await self.execute(sql, konkurs_id, gift, fetchrow=True)

    async def select_all_konkurs_presents(self):
        sql = "SELECT * FROM konkurs_presents"
        return await self.execute(sql, fetch=True)
    #get one konkurspresent
    async def select_one_konkurs_present(   self):
        sql = "SELECT * FROM konkurs_presents LIMIT 1"
        return await self.execute(sql, fetchrow=True)

    async def select_one_konkurs_presentbyid(self, id):
        sql = "SELECT * FROM konkurs_presents WHERE id = $1"
        return await self.execute(sql, id, fetchrow=True)
    async def get_presents_by_konkurs_id(self, konkurs_id):
        sql = "SELECT * FROM konkurs_presents WHERE konkurs_id = $1"
        return await self.execute(sql, konkurs_id, fetch=True)

    async def get_konkurs_title_by_present_id(self, present_id):
        sql = """
            SELECT k.title
            FROM konkurs_presents p
            JOIN kokurslar_table k ON p.konkurs_id = k.id
            WHERE p.id = $1
        """
        return await self.execute(sql, present_id, fetchval=True)
    # get by title
    async def get_present_id_by_konkurs_title(self, title):
        sql = """
            SELECT p.id
            FROM konkurs_presents p
            JOIN kokurslar_table k ON p.konkurs_id = k.id
            WHERE k.title = $1
            LIMIT 1
        """
        return await self.execute(sql, title, fetchval=True)
    ##delete by id
    async def delete_konkurs_present_by_id(self, id):
        sql = "DELETE FROM konkurs_presents WHERE id = $1"
        return await self.execute(sql, id, execute=True)
    async def update_konkurs_present(self, id, **kwargs):
        fields = ", ".join([f"{key} = ${i + 2}" for i, key in enumerate(kwargs)])
        values = list(kwargs.values())
        sql = f"UPDATE konkurs_presents SET {fields} WHERE id = $1 RETURNING *"
        return await self.execute(sql, id, *values, fetchrow=True)


    async def delete_all_konkurs_presents(self):
        sql = "DELETE FROM konkurs_presents WHERE TRUE"
        return await self.execute(sql, execute=True)

    async def drop_konkurs_presents_table(self):
        await self.execute("DROP TABLE konkurs_presents", execute=True)
    ###temp
    async def create_table_temp_referral(self):
        sql = """
            CREATE TABLE IF NOT EXISTS konkursbot_temp_referral (
                user_id BIGINT PRIMARY KEY,
                referal_id BIGINT,
                saved_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """
        await self.execute(sql, execute=True)

    async def save_temp_referral(self, user_id, referal_id):
        sql = """
            INSERT INTO konkursbot_temp_referral (user_id, referal_id)
            VALUES ($1, $2)
            ON CONFLICT (user_id) DO UPDATE SET referal_id = EXCLUDED.referal_id;
        """
        await self.execute(sql, user_id, referal_id, execute=True)

    async def get_temp_referral(self, user_id):
        sql = "SELECT referal_id FROM konkursbot_temp_referral WHERE user_id = $1"
        row = await self.execute(sql, user_id, fetchrow=True)
        return row["referal_id"] if row else None

    async def delete_temp_referral(self, user_id):
        sql = "DELETE FROM konkursbot_temp_referral WHERE user_id = $1"
        await self.execute(sql, user_id, execute=True)
