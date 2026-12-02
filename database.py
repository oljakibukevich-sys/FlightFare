from pymongo import MongoClient

client = MongoClient("mongodb://localhost:27017/")

db = client["flight_fare_bd"]

if __name__ == "__main__":
    client.admin.command("ping")
    print("Підключення до MongoDB успішне!")
    print("Колекції бази даних:")

    for collection in db.list_collection_names():
        print(collection)