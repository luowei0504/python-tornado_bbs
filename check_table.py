import asyncio
from database import db

async def check_table():
    try:
        await db.connect()
        result = await db.fetchall('SHOW COLUMNS FROM users')
        print('用户表结构:')
        for row in result:
            print(row)
        await db.close()
        return True
    except Exception as e:
        print(f'检查表结构失败: {e}')
        return False

if __name__ == '__main__':
    asyncio.run(check_table())
