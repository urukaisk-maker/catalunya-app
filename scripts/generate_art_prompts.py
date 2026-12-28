#!/usr/bin/env python3
"""Genera prompts editoriales individuales para las imágenes de todas las fichas."""
from pathlib import Path
import json
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent))
import generate_content_images as content

SUBJECTS = {
"monuments": {
"Sagrada Família":"La Sagrada Familia basilica in Barcelona by Antoni Gaudi, intricate stone spires at dusk",
"Park Güell":"Park Güell in Barcelona by Antoni Gaudi, colourful trencadís mosaic terrace and organic architecture",
"Catedral de Girona":"Girona Cathedral, monumental Gothic facade and long staircase above the old city",
"Teatre-Museu Dalí":"Teatre-Museo Dali in Figueres, surrealist theatrical facade with giant eggs and red brick",
"Seu Vella":"Seu Vella of Lleida, Romanesque old cathedral on a hill above the city",
"Amfiteatre de Tarraco":"Roman amphitheatre of Tarraco in Tarragona, ancient stone arches by the Mediterranean",
"Castell de Miravet":"Templar castle of Miravet above the Ebre river in southern Catalonia",
"Monestir de Montserrat":"Montserrat monastery beneath dramatic serrated mountain peaks",
"Cripta de la Colònia Güell":"Crypt of Colonia Guell by Antoni Gaudi, brick columns and undulating tiled roof",
"Monestir de Poblet":"Poblet Monastery, Cistercian fortified walls, cloister and royal pantheon",
"Monestir de Santes Creus":"Santes Creus Monastery, Cistercian Romanesque and Gothic stonework",
"Castell de Cardona":"Cardona Castle, medieval fortress rising above the Salt Valley",
"Catedral de Tarragona":"Tarragona Cathedral, Romanesque cloister and Gothic facade in the Roman city",
"Aqüeducte de les Ferreres":"Aqueduct of the Ferreres, the Devil's Bridge near Tarragona",
"Catedral de la Seu d'Urgell":"Cathedral of La Seu d'Urgell, Romanesque cloister in the Pyrenees",
"Església de Sant Climent de Taüll":"Sant Climent de Taüll Romanesque church and square bell tower in the Boí Valley",
"Monestir de Ripoll":"Ripoll Monastery, Romanesque portal and monastery in the Pyrenees",
"Castell de Peralada":"Peralada Castle, historic fortified residence and library in Empordà",
"Banys Àrabs de Girona":"Arab Baths of Girona, medieval stone bathhouse beside the river",
"Castell de Sant Ferran":"Sant Ferran Castle in Figueres, vast eighteenth-century military fortress",
"Catedral de Lleida (Seu Nova)":"Seu Nova cathedral of Lleida, monumental Baroque religious architecture",
"La Paeria":"La Paeria civic palace in Lleida, Gothic civil architecture and stone facade",
"Castell de Lleida (La Suda)": "La Suda fortress of Lleida on a hill above the Segre river",
"Catedral de Tortosa":"Tortosa Cathedral, Gothic cathedral beside the former Templar castle",
"Castell de Tortosa":"Tortosa castle-cathedral complex overlooking the Ebre river",
"Monestir de Sant Cugat":"Sant Cugat Monastery, Romanesque cloister and carved capitals",
"Palau de la Música Catalana":"Palau de la Música Catalana in Barcelona, modernista concert hall and stained glass",
"Hospital de Sant Pau":"Hospital de Sant Pau in Barcelona, modernista brick pavilions and decorative mosaics",
"Casa Batlló":"Casa Batlló in Barcelona by Antoni Gaudi, undulating facade and dragon-scale roof",
"La Pedrera (Casa Milà)":"La Pedrera Casa Mila in Barcelona by Antoni Gaudi, rippling stone facade and sculptural roof",
},
"comarques": {
"Barcelonès":"Barcelona city, dense urban architecture beside the Mediterranean",
"Vallès Occidental":"Sabadell and the industrial-urban landscape of Valles Occidental",
"Maresme":"Mataro and the coastal hills of Maresme",
"Baix Llobregat":"Sant Feliu de Llobregat and the Llobregat river landscape",
"Selva":"Santa Coloma de Farners and the green forests of Selva",
"Baix Empordà":"La Bisbal d'Empordà and the medieval coastal landscape of Baix Empordà",
"Gironès":"Girona city and the Ter river landscape",
"Segrià":"Lleida and the Segre river plain",
"Vall d'Aran":"Val d'Aran, Vielha, Pyrenean valley and Baqueira-Beret",
"Urgell":"Tàrrega and the agricultural plains of Urgell",
"Tarragonès":"Tarragona and the Mediterranean Roman landscape",
"Baix Camp":"Reus and the agricultural landscape of Baix Camp",
"Montsià":"Amposta and the Ebre delta region of Montsia",
"Alt Penedès":"Vilafranca del Penedès and vineyards of cava country",
"Anoia":"Igualada and the industrial textile heritage of Anoia",
"Bages":"Manresa and Montserrat mountain in Bages",
"Berguedà":"Berga, Pedraforca mountain and the Patum tradition in Berguedà",
"Garraf":"Vilanova i la Geltrú and the rocky Garraf coast",
"Moianès":"Moià and the rural plateau of Moianès",
"Osona":"Vic, its porticoed main square and the agricultural landscape of Osona",
"Vallès Oriental":"Granollers and the Montseny gateway in Valles Oriental",
"Alt Empordà":"Figueres, Dali heritage, Costa Brava and the Emporda landscape",
"Garrotxa":"Olot, volcanic cones, Fageda d'en Jordà and the Garrotxa volcanic zone",
"Pla de l'Estany":"Banyoles lake and its karstic landscape",
"Ripollès":"Ripoll, the monastery and the Pyrenean landscape of Ripollès",
"Alt Urgell":"La Seu d'Urgell, the Segre river and the Pyrenees",
"Alta Ribagorça":"Boí Valley Romanesque churches and Aigüestortes in Alta Ribagorça",
"Garrigues":"Les Borges Blanques, olive groves and olive oil country",
"Noguera":"Balaguer, the Segre river and Montsec in Noguera",
"Pallars Jussà":"Tremp, Mont-rebei gorge and Montsec in Pallars Jussà",
"Pallars Sobirà":"Sort, Aigüestortes and high Pyrenean mountains",
"Pla d'Urgell":"Mollerussa and irrigated fruit-growing plains of Pla d'Urgell",
"Segarra":"Cervera and the cereal-growing plateau of Segarra",
"Solsonès":"Solsona, oak woods and pre-Pyrenean landscapes",
"Val d'Aran":"Val d'Aran, Vielha and Aranese Pyrenean culture",
"Alt Camp":"Valls, calçots and castellers in Alt Camp",
"Baix Ebre":"Tortosa, the Ebre river and the Ebro Delta",
"Baix Penedès":"El Vendrell, Pau Casals and the maritime Penedès coast",
"Conca de Barberà":"Montblanc medieval walls, Poblet and wine country",
"Priorat":"Falset and terraced slate vineyards of Priorat",
"Ribera d'Ebre":"Móra d'Ebre and the Ebre river landscape",
"Terra Alta":"Gandesa, abrupt terrain, vineyards and olive groves between the Ebre and Ports",
},
"plats": {
"Calçotada":"calçotada in Valls, grilled green onions on a fire with romesco sauce",
"Pa amb tomàquet":"pa amb tomàquet, rustic Catalan bread rubbed with tomato, olive oil and salt",
"Trinxat de la Cerdanya":"trinxat de la Cerdanya, Pyrenean cabbage and potato dish with cured meat",
"Crema Catalana":"crema catalana dessert with caramelised sugar crust in a shallow dish",
"Escudella i carn d'olla":"escudella i carn d'olla, Catalan winter soup with vegetables, meat and pilota",
"Suquet de peix":"suquet de peix, Catalan fish stew with potatoes, rockfish and picada",
},
"festes": {
"Els Castellers":"castellers human towers in Catalonia, strength, balance and teamwork",
"Diada de Sant Jordi":"Sant Jordi day in Barcelona, book and rose stalls along a street",
"Correfocs":"correfoc in Catalonia, costumed devils dancing beneath sparks and fire at night",
"La Patum de Berga":"Patum de Berga, Corpus Christi fire festival with traditional figures",
},
"geografia": {
"Pica d'Estats":"Pica d'Estats mountain in the Catalan Pyrenees",
"Montseny":"Montseny mountain landscape, forests and peaks",
"Montserrat":"Montserrat mountains, serrated rock formations and monastery",
"Pedraforca":"Pedraforca mountain in the pre-Pyrenees",
"Riu Ebre":"the Ebre river landscape in Catalonia",
"Riu Ter":"the Ter river landscape in Catalonia",
"Riu Llobregat":"the Llobregat river landscape in Catalonia",
"Riu Segre":"the Segre river landscape in Catalonia",
"Parc Nacional d'Aigüestortes":"Aigüestortes National Park, Pyrenean lakes and mountains",
"Delta de l'Ebre":"Ebre Delta wetlands, rice fields and waterways",
"Cap de Creus":"Cap de Creus rocky coastline and surreal geological formations",
"Zona Volcànica de la Garrotxa":"Garrotxa volcanic landscape, Fageda d'en Jordà and volcanic cones",
"Vall de Núria":"Núria valley in the Pyrenees with the sanctuary and mountain lake",
"Vall de Boí":"Boí Valley, Romanesque churches and high Pyrenean scenery",
},
"cultura": {
"La Senyera":"Catalan senyera flag, yellow cloth with four red stripes",
"Els Segadors":"Els Segadors Catalan national anthem, historical revolutionary imagery",
"Sant Jordi":"Sant Jordi, Catalan tradition of books and roses",
"La Diada Nacional":"Diada Nacional de Catalunya, senyera flags and public commemoration",
"Els Castellers":"castellers human towers, cultural tradition of Catalonia",
"La Sardana":"sardana circle dance in Catalonia",
"La Barretina":"barretina, traditional red Catalan cap",
"El Caganer":"caganer, traditional Catalan nativity figure",
"El Tió de Nadal":"Tió de Nadal, Catalan Christmas log tradition",
"L'Escut de Catalunya":"Catalan coat of arms, four red bars on a yellow shield",
"El Cant de la Sibil·la":"Cant de la Sibil·la, medieval Catalan Christmas chant",
"El Ball de Bastons":"ball de bastons, traditional Catalan stick dance",
},
"dites": {
"Qui no vulgui pols, que no vagi a l'era":"a Catalan threshing floor in summer, dust and sheaves of wheat, visual metaphor for the saying",
"Tocar el voraviu":"a moment of suspense and anticipation, visual metaphor for the Catalan saying",
"Bufar i fer ampolles":"empty glass bottles and a playful visual metaphor for the Catalan saying",
"Estar tocat del bolet":"a surreal mushroom-inspired scene for the Catalan saying",
"Tenir el cap a la lluna":"a dreamy person looking at the moon, visual metaphor for the Catalan saying",
"Anar de bòlit":"a confused wandering journey, visual metaphor for the Catalan saying",
"Ser més llarg que un dia sense pa":"an empty bread table and a long Catalan phrase, visual metaphor for the saying",
}}

STYLE = ("Professional editorial fine-art photography or cinematic concept photography, realistic materials, "
         "sophisticated muted palette, restrained warm and cool contrast, atmospheric depth, elegant composition, "
         "high dynamic range, premium travel magazine and art-book quality, horizontal 16:9 landscape composition, "
         "no text, no logos, no watermark, no cartoon, no clipart, no childish illustration.")

def prompts():
    result = []
    names = content.collect_names()
    for category, values in names.items():
        for name in values:
            subject = SUBJECTS.get(category, {}).get(name)
            if not subject:
                raise ValueError(f'Missing subject: {category}: {name}')
            result.append({'category': category, 'name': name, 'slug': content.slugify(name),
                           'prompt': f'{subject}. {STYLE}'})
    return result

if __name__ == '__main__':
    print(json.dumps(prompts(), ensure_ascii=False, indent=2))
