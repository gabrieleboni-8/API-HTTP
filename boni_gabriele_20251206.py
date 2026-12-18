import asyncio
import tornado.web
import tornado.escape
import json
from bson import ObjectId
from pymongo import AsyncMongoClient

client = AsyncMongoClient("mongodb://localhost:27017") # mongo è il nome del container da mettere al posto di localhost
db = client["media_db"]
media_collection = db["media"]

class MediaHandler(tornado.web.RequestHandler):

    async def get(self):
        filtro = {}
        title = self.get_query_argument("title", None)
        category = self.get_query_argument("category", None)
        genre = self.get_query_argument("genre", None)
        min_rating = self.get_query_argument("min_rating", None)
        if title:
            filtro["title"] = title  
        
        if category:
            if category != "film" or category != "serie":
                self.set_status(400)
                self.write({"error" : "category dev'essere film o serie"})
                return
            filtro["category"] = category
        
        if genre:
            filtro["genre"] = genre
        
        if min_rating and (min_rating <= 10 and min_rating > 0 and isinstance(min_rating, int)):
            if not (min_rating <= 10 and min_rating > 0 and isinstance(min_rating, int)):
                self.set_status(400)
                self.write({"error" : "min_rating dev'essere tra 1 e 10"})
                return
            filtro["min_rating"] = min_rating

        medias = await media_collection.find(filtro).to_list()
        for media in medias:
            media["_id"] = str(media["_id"])

        self.write(medias)

    async def post(self):
        dati = json.loads(self.request.body)
        if "title" not in dati or "category" not in dati or "genre" not in dati or "rating" not in dati:
            self.set_status(400)
            self.write({"error" : "servono i campi title, category, genre e rating"})
            return
        
        if dati["category"] != "serie" or dati["category"] != "film":
            self.set_status(400)
            self.write({"error" : "category dev'essere film o serie"})
            return

        if not isinstance(dati["rating"], int) and  dati["rating"] <= 10 and dati["rating"] > 0:
            self.set_status(400)
            self.write({"error" : "rating dev'essere tra 1 e 10"})
            return

        risultato = await media_collection.insert_one(dati)
        dati["_id"] = str(risultato.inserted_id)

        self.set_status(201)
        self.write(dati)

    async def put(self):
        pass

    async def delete(self):
        pass

class MediaHandlerID(tornado.web.RequestHandler):

    async def get(self, id):
        if not ObjectId.is_valid(id):
            self.set_status(404)
            self.write({"errore": "media non trovato"})
            return

        media = await media_collection.find_one({"_id" : ObjectId(id)})

        media["_id"] = id
        self.write(media)

    async def put(self, id):
        dati = json.loads(self.request.body)

        if not ObjectId.is_valid(id):
            self.set_status(404)
            self.write({"errore": "studente non trovato"})
            return

        if not isinstance(dati["title"], str):
            self.set_status(400)
            self.write({"error" : "titolo non valido"})
            return

        if not isinstance(dati["genre"], str):
            self.set_status(400)
            self.write({"error" : "titolo non valido"})
            return

        if dati["category"] != "serie" or dati["category"] != "film":
            self.set_status(400)
            self.write({"error" : "category dev'essere film o serie"})
            return
        
        if not isinstance(dati["rating"], int) and  dati["rating"] <= 10 and dati["rating"] > 0:
            self.set_status(400)
            self.write({"error" : "rating dev'essere tra 1 e 10"})
            return

        risultato = await media_collection.replace_one({"_id" : ObjectId(id)}, dati)
        if risultato.matched_count == 0:
            self.set_status(404)
            self.write({"errore": "studente non trovato"})
            return

        dati["_id"] = id
        self.write(dati)

    async def delete(self, id):
        if not ObjectId.is_valid(id):
            self.set_status(404)
            self.write({"errore": "studente non trovato"})
            return

        risultato = await media_collection.delete_one({"_id": ObjectId(id)})
        if risultato.deleted_count == 0:
            self.set_status(404)
            self.write({"errore": "media non trovato"})
            return

        self.set_status(204)
        self.write({"eliminato" : str(id)})
       

def make_app():
    return tornado.web.Application([
        (r"/media", MediaHandler),
        (r"/media/([0-9a-fA-F]{24})", MediaHandlerID)
    ])


async def main():
    app = make_app()
    app.listen(8888)
    print("Server avviato su http://localhost:8888/media")
    await asyncio.Event().wait()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nServer arrestato.")
    except Exception as e:
        print(f"Errore critico: {e}")
