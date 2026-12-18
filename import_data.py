import asyncio
import json
from pymongo import AsyncMongoClient

async def main():
    client = AsyncMongoClient("mongodb://localhost:27017")
    db = client["media_db"]
    media_collection = db["media"]

    with open("Data.json", "r", encoding="utf-8") as f:
        data = json.load(f)

    print("Svuoto la collezione")
    await media_collection.delete_many({})

    print("Inserisco i documenti")
    result = await media_collection.insert_many(data)

    print(f"Inseriti {len(result.inserted_ids)} documenti.")
    print("Operazione completata")

    await client.close()


if __name__ == "__main__":
    asyncio.run(main())
