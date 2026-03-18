import asyncio
import asyncpg

async def main():
    url = "postgresql://DWMUSERDEV:ymVljU%40eSYjRMs%402kc-u@10.2.1.4:5432/dwm_enterprise_dev"
    try:
        conn = await asyncpg.connect(url)
        with open(r"shared\dwm_shared\db\dwm_database_setup.sql", "r", encoding="utf-8") as f:
            sql = f.read()
            
        await conn.execute(sql)
        print("SQL script executed successfully")
        await conn.close()
    except Exception as e:
        print(f"Error: {e}")

asyncio.run(main())
