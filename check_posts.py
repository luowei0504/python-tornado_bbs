import asyncio
from database import db

async def check_posts():
    await db.connect()
    try:
        posts = await db.fetch_all('SELECT * FROM posts LIMIT 5')
        comments = await db.fetch_all('SELECT * FROM comments LIMIT 5')
        print('Posts:', posts)
        print('Comments:', comments)
    finally:
        await db.disconnect()

if __name__ == '__main__':
    asyncio.run(check_posts())