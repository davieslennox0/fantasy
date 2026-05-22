"""
Register all World Cup 2026 players onchain
Top 5 players per team = 240 players total
"""
import os, json, time
from web3 import Web3
from dotenv import load_dotenv

load_dotenv()

w3 = Web3(Web3.HTTPProvider(os.getenv("RPC_URL", "https://rpc.xlayer.tech")))
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
WALLET = Web3.to_checksum_address(os.getenv("WALLET_ADDRESS"))
CHAIN_ID = int(os.getenv("CHAIN_ID", 196))

with open("abis/PlayerCard.json") as f:
    abi = json.load(f)

card = w3.eth.contract(
    address=Web3.to_checksum_address(os.getenv("PLAYER_CARD_ADDRESS")),
    abi=abi
)

# Top 5 players per team (player_id, name, team, position, nationality)
PLAYERS = [
    # USA
    (1,"Christian Pulisic","USA","Forward","USA"),
    (2,"Tyler Adams","USA","Midfielder","USA"),
    (3,"Matt Turner","USA","Goalkeeper","USA"),
    (4,"Weston McKennie","USA","Midfielder","USA"),
    (5,"Gio Reyna","USA","Forward","USA"),
    # Mexico
    (6,"Hirving Lozano","Mexico","Forward","Mexico"),
    (7,"Edson Alvarez","Mexico","Midfielder","Mexico"),
    (8,"Guillermo Ochoa","Mexico","Goalkeeper","Mexico"),
    (9,"Raul Jimenez","Mexico","Forward","Mexico"),
    (10,"Santiago Gimenez","Mexico","Forward","Mexico"),
    # Canada
    (11,"Alphonso Davies","Canada","Defender","Canada"),
    (12,"Jonathan David","Canada","Forward","Canada"),
    (13,"Milan Borjan","Canada","Goalkeeper","Canada"),
    (14,"Tajon Buchanan","Canada","Forward","Canada"),
    (15,"Stephen Eustaquio","Canada","Midfielder","Canada"),
    # England
    (16,"Jude Bellingham","England","Midfielder","England"),
    (17,"Harry Kane","England","Forward","England"),
    (18,"Phil Foden","England","Midfielder","England"),
    (19,"Bukayo Saka","England","Forward","England"),
    (20,"Jordan Pickford","England","Goalkeeper","England"),
    # France
    (21,"Kylian Mbappe","France","Forward","France"),
    (22,"Antoine Griezmann","France","Forward","France"),
    (23,"Ousmane Dembele","France","Forward","France"),
    (24,"Aurelien Tchouameni","France","Midfielder","France"),
    (25,"Mike Maignan","France","Goalkeeper","France"),
    # Germany
    (26,"Florian Wirtz","Germany","Midfielder","Germany"),
    (27,"Kai Havertz","Germany","Forward","Germany"),
    (28,"Jamal Musiala","Germany","Midfielder","Germany"),
    (29,"Manuel Neuer","Germany","Goalkeeper","Germany"),
    (30,"Leroy Sane","Germany","Forward","Germany"),
    # Spain
    (31,"Pedri","Spain","Midfielder","Spain"),
    (32,"Lamine Yamal","Spain","Forward","Spain"),
    (33,"Alvaro Morata","Spain","Forward","Spain"),
    (34,"Rodri","Spain","Midfielder","Spain"),
    (35,"Unai Simon","Spain","Goalkeeper","Spain"),
    # Portugal
    (36,"Cristiano Ronaldo","Portugal","Forward","Portugal"),
    (37,"Bruno Fernandes","Portugal","Midfielder","Portugal"),
    (38,"Rafael Leao","Portugal","Forward","Portugal"),
    (39,"Bernardo Silva","Portugal","Midfielder","Portugal"),
    (40,"Diogo Costa","Portugal","Goalkeeper","Portugal"),
    # Netherlands
    (41,"Virgil van Dijk","Netherlands","Defender","Netherlands"),
    (42,"Xavi Simons","Netherlands","Midfielder","Netherlands"),
    (43,"Cody Gakpo","Netherlands","Forward","Netherlands"),
    (44,"Memphis Depay","Netherlands","Forward","Netherlands"),
    (45,"Bart Verbruggen","Netherlands","Goalkeeper","Netherlands"),
    # Belgium
    (46,"Romelu Lukaku","Belgium","Forward","Belgium"),
    (47,"Kevin De Bruyne","Belgium","Midfielder","Belgium"),
    (48,"Jeremy Doku","Belgium","Forward","Belgium"),
    (49,"Axel Witsel","Belgium","Midfielder","Belgium"),
    (50,"Koen Casteels","Belgium","Goalkeeper","Belgium"),
    # Croatia
    (51,"Luka Modric","Croatia","Midfielder","Croatia"),
    (52,"Ivan Perisic","Croatia","Forward","Croatia"),
    (53,"Dominik Livakovic","Croatia","Goalkeeper","Croatia"),
    (54,"Mateo Kovacic","Croatia","Midfielder","Croatia"),
    (55,"Andrej Kramaric","Croatia","Forward","Croatia"),
    # Switzerland
    (56,"Granit Xhaka","Switzerland","Midfielder","Switzerland"),
    (57,"Xherdan Shaqiri","Switzerland","Forward","Switzerland"),
    (58,"Yann Sommer","Switzerland","Goalkeeper","Switzerland"),
    (59,"Breel Embolo","Switzerland","Forward","Switzerland"),
    (60,"Manuel Akanji","Switzerland","Defender","Switzerland"),
    # Austria
    (61,"Marcel Sabitzer","Austria","Midfielder","Austria"),
    (62,"Marko Arnautovic","Austria","Forward","Austria"),
    (63,"Patrick Pentz","Austria","Goalkeeper","Austria"),
    (64,"David Alaba","Austria","Defender","Austria"),
    (65,"Christoph Baumgartner","Austria","Midfielder","Austria"),
    # Norway
    (66,"Erling Haaland","Norway","Forward","Norway"),
    (67,"Martin Odegaard","Norway","Midfielder","Norway"),
    (68,"Alexander Sorloth","Norway","Forward","Norway"),
    (69,"Orjan Nyland","Norway","Goalkeeper","Norway"),
    (70,"Stefan Strandberg","Norway","Defender","Norway"),
    # Scotland
    (71,"Andrew Robertson","Scotland","Defender","Scotland"),
    (72,"Scott McTominay","Scotland","Midfielder","Scotland"),
    (73,"Angus Gunn","Scotland","Goalkeeper","Scotland"),
    (74,"Che Adams","Scotland","Forward","Scotland"),
    (75,"John McGinn","Scotland","Midfielder","Scotland"),
    # Czechia
    (76,"Patrik Schick","Czechia","Forward","Czechia"),
    (77,"Tomas Soucek","Czechia","Midfielder","Czechia"),
    (78,"Jiri Pavlenka","Czechia","Goalkeeper","Czechia"),
    (79,"Vladimir Coufal","Czechia","Defender","Czechia"),
    (80,"Alex Kral","Czechia","Midfielder","Czechia"),
    # Turkey
    (81,"Hakan Calhanoglu","Turkey","Midfielder","Turkey"),
    (82,"Arda Guler","Turkey","Midfielder","Turkey"),
    (83,"Burak Yilmaz","Turkey","Forward","Turkey"),
    (84,"Ugurcan Cakir","Turkey","Goalkeeper","Turkey"),
    (85,"Zeki Celik","Turkey","Defender","Turkey"),
    # Sweden
    (86,"Victor Lindelof","Sweden","Defender","Sweden"),
    (87,"Alexander Isak","Sweden","Forward","Sweden"),
    (88,"Robin Olsen","Sweden","Goalkeeper","Sweden"),
    (89,"Dejan Kulusevski","Sweden","Midfielder","Sweden"),
    (90,"Emil Forsberg","Sweden","Midfielder","Sweden"),
    # Bosnia
    (91,"Edin Dzeko","Bosnia","Forward","Bosnia"),
    (92,"Miralem Pjanic","Bosnia","Midfielder","Bosnia"),
    (93,"Ibrahim Sehic","Bosnia","Goalkeeper","Bosnia"),
    (94,"Sead Kolasinac","Bosnia","Defender","Bosnia"),
    (95,"Amer Gojak","Bosnia","Midfielder","Bosnia"),
    # Argentina
    (96,"Lionel Messi","Argentina","Forward","Argentina"),
    (97,"Julian Alvarez","Argentina","Forward","Argentina"),
    (98,"Enzo Fernandez","Argentina","Midfielder","Argentina"),
    (99,"Emiliano Martinez","Argentina","Goalkeeper","Argentina"),
    (100,"Rodrigo De Paul","Argentina","Midfielder","Argentina"),
    # Brazil
    (101,"Vinicius Jr","Brazil","Forward","Brazil"),
    (102,"Rodrygo","Brazil","Forward","Brazil"),
    (103,"Alisson","Brazil","Goalkeeper","Brazil"),
    (104,"Marquinhos","Brazil","Defender","Brazil"),
    (105,"Casemiro","Brazil","Midfielder","Brazil"),
    # Colombia
    (106,"Luis Diaz","Colombia","Forward","Colombia"),
    (107,"James Rodriguez","Colombia","Midfielder","Colombia"),
    (108,"David Ospina","Colombia","Goalkeeper","Colombia"),
    (109,"Jhon Cordoba","Colombia","Forward","Colombia"),
    (110,"Davinson Sanchez","Colombia","Defender","Colombia"),
    # Ecuador
    (111,"Enner Valencia","Ecuador","Forward","Ecuador"),
    (112,"Moises Caicedo","Ecuador","Midfielder","Ecuador"),
    (113,"Alexander Dominguez","Ecuador","Goalkeeper","Ecuador"),
    (114,"Jeremy Sarmiento","Ecuador","Forward","Ecuador"),
    (115,"Piero Hincapie","Ecuador","Defender","Ecuador"),
    # Uruguay
    (116,"Darwin Nunez","Uruguay","Forward","Uruguay"),
    (117,"Federico Valverde","Uruguay","Midfielder","Uruguay"),
    (118,"Sebastian Coates","Uruguay","Defender","Uruguay"),
    (119,"Fernando Muslera","Uruguay","Goalkeeper","Uruguay"),
    (120,"Ronald Araujo","Uruguay","Defender","Uruguay"),
    # Paraguay
    (121,"Miguel Almiron","Paraguay","Midfielder","Paraguay"),
    (122,"Julio Enciso","Paraguay","Forward","Paraguay"),
    (123,"Antony Silva","Paraguay","Goalkeeper","Paraguay"),
    (124,"Junior Alonso","Paraguay","Defender","Paraguay"),
    (125,"Matias Rojas","Paraguay","Midfielder","Paraguay"),
    # Panama
    (126,"Roman Torres","Panama","Defender","Panama"),
    (127,"Armando Cooper","Panama","Midfielder","Panama"),
    (128,"Jaime Penedo","Panama","Goalkeeper","Panama"),
    (129,"Luis Tejada","Panama","Forward","Panama"),
    (130,"Anibal Godoy","Panama","Midfielder","Panama"),
    # Curacao
    (131,"Cuco Martina","Curacao","Defender","Curacao"),
    (132,"Leandro Bacuna","Curacao","Midfielder","Curacao"),
    (133,"Eloy Room","Curacao","Goalkeeper","Curacao"),
    (134,"Quiency Menig","Curacao","Forward","Curacao"),
    (135,"Juninho","Curacao","Midfielder","Curacao"),
    # Haiti
    (136,"Duckens Nazon","Haiti","Forward","Haiti"),
    (137,"James Peneau","Haiti","Midfielder","Haiti"),
    (138,"Johny Placide","Haiti","Goalkeeper","Haiti"),
    (139,"Kevin Lafrance","Haiti","Forward","Haiti"),
    (140,"Mechack Jerome","Haiti","Defender","Haiti"),
    # Morocco
    (141,"Achraf Hakimi","Morocco","Defender","Morocco"),
    (142,"Hakim Ziyech","Morocco","Midfielder","Morocco"),
    (143,"Yassine Bounou","Morocco","Goalkeeper","Morocco"),
    (144,"Youssef En-Nesyri","Morocco","Forward","Morocco"),
    (145,"Sofiane Boufal","Morocco","Forward","Morocco"),
    # Senegal
    (146,"Sadio Mane","Senegal","Forward","Senegal"),
    (147,"Edouard Mendy","Senegal","Goalkeeper","Senegal"),
    (148,"Kalidou Koulibaly","Senegal","Defender","Senegal"),
    (149,"Idrissa Gueye","Senegal","Midfielder","Senegal"),
    (150,"Ismaila Sarr","Senegal","Forward","Senegal"),
    # Nigeria
    (151,"Victor Osimhen","Nigeria","Forward","Nigeria"),
    (152,"Wilfred Ndidi","Nigeria","Midfielder","Nigeria"),
    (153,"Francis Uzoho","Nigeria","Goalkeeper","Nigeria"),
    (154,"Samuel Chukwueze","Nigeria","Forward","Nigeria"),
    (155,"William Troost-Ekong","Nigeria","Defender","Nigeria"),
    # Egypt
    (156,"Mohamed Salah","Egypt","Forward","Egypt"),
    (157,"Mohamed El-Shenawy","Egypt","Goalkeeper","Egypt"),
    (158,"Ahmed Hegazi","Egypt","Defender","Egypt"),
    (159,"Trezeguet","Egypt","Forward","Egypt"),
    (160,"Tarek Hamed","Egypt","Midfielder","Egypt"),
    # Cameroon
    (161,"Vincent Aboubakar","Cameroon","Forward","Cameroon"),
    (162,"Andre Onana","Cameroon","Goalkeeper","Cameroon"),
    (163,"Eric Maxim Choupo-Moting","Cameroon","Forward","Cameroon"),
    (164,"Collins Fai","Cameroon","Defender","Cameroon"),
    (165,"Jean-Eric Maxim","Cameroon","Midfielder","Cameroon"),
    # South Africa
    (166,"Percy Tau","South Africa","Forward","South Africa"),
    (167,"Ronwen Williams","South Africa","Goalkeeper","South Africa"),
    (168,"Bongani Zungu","South Africa","Midfielder","South Africa"),
    (169,"Themba Zwane","South Africa","Forward","South Africa"),
    (170,"Siyanda Xulu","South Africa","Defender","South Africa"),
    # Tunisia
    (171,"Wahbi Khazri","Tunisia","Forward","Tunisia"),
    (172,"Aymen Dahmen","Tunisia","Goalkeeper","Tunisia"),
    (173,"Yassine Meriah","Tunisia","Defender","Tunisia"),
    (174,"Hannibal Mejbri","Tunisia","Midfielder","Tunisia"),
    (175,"Dylan Bronn","Tunisia","Defender","Tunisia"),
    # Algeria
    (176,"Riyad Mahrez","Algeria","Forward","Algeria"),
    (177,"Islam Slimani","Algeria","Forward","Algeria"),
    (178,"Rais Mbolhi","Algeria","Goalkeeper","Algeria"),
    (179,"Ismail Bennacer","Algeria","Midfielder","Algeria"),
    (180,"Djamel Benlamri","Algeria","Defender","Algeria"),
    # Mali
    (181,"Moussa Marega","Mali","Forward","Mali"),
    (182,"Hamari Traore","Mali","Defender","Mali"),
    (183,"Ibrahim Mounkoro","Mali","Goalkeeper","Mali"),
    (184,"Moussa Djenepo","Mali","Forward","Mali"),
    (185,"Diadie Samassekou","Mali","Midfielder","Mali"),
    # Ivory Coast
    (186,"Sebastien Haller","Ivory Coast","Forward","Ivory Coast"),
    (187,"Franck Kessie","Ivory Coast","Midfielder","Ivory Coast"),
    (188,"Serge Aurier","Ivory Coast","Defender","Ivory Coast"),
    (189,"Wilfried Zaha","Ivory Coast","Forward","Ivory Coast"),
    (190,"Badra Sangare","Ivory Coast","Goalkeeper","Ivory Coast"),
    # Japan
    (191,"Takumi Minamino","Japan","Forward","Japan"),
    (192,"Daichi Kamada","Japan","Midfielder","Japan"),
    (193,"Shuichi Gonda","Japan","Goalkeeper","Japan"),
    (194,"Yukinari Sugawara","Japan","Defender","Japan"),
    (195,"Junya Ito","Japan","Forward","Japan"),
    # South Korea
    (196,"Son Heung-min","South Korea","Forward","South Korea"),
    (197,"Lee Kang-in","South Korea","Midfielder","South Korea"),
    (198,"Kim Min-jae","South Korea","Defender","South Korea"),
    (199,"Kim Seung-gyu","South Korea","Goalkeeper","South Korea"),
    (200,"Hwang Hee-chan","South Korea","Forward","South Korea"),
    # Iran
    (201,"Mehdi Taremi","Iran","Forward","Iran"),
    (202,"Sardar Azmoun","Iran","Forward","Iran"),
    (203,"Ali Beiranvand","Iran","Goalkeeper","Iran"),
    (204,"Alireza Jahanbakhsh","Iran","Forward","Iran"),
    (205,"Ehsan Hajsafi","Iran","Defender","Iran"),
    # Saudi Arabia
    (206,"Saleh Al-Shehri","Saudi Arabia","Forward","Saudi Arabia"),
    (207,"Mohamed Kanno","Saudi Arabia","Midfielder","Saudi Arabia"),
    (208,"Mohammed Al-Owais","Saudi Arabia","Goalkeeper","Saudi Arabia"),
    (209,"Ali Al-Bulaihi","Saudi Arabia","Defender","Saudi Arabia"),
    (210,"Sami Al-Najei","Saudi Arabia","Midfielder","Saudi Arabia"),
    # Australia
    (211,"Mathew Leckie","Australia","Forward","Australia"),
    (212,"Aaron Mooy","Australia","Midfielder","Australia"),
    (213,"Mat Ryan","Australia","Goalkeeper","Australia"),
    (214,"Harry Souttar","Australia","Defender","Australia"),
    (215,"Martin Boyle","Australia","Forward","Australia"),
    # Qatar
    (216,"Akram Afif","Qatar","Forward","Qatar"),
    (217,"Almoez Ali","Qatar","Forward","Qatar"),
    (218,"Saad Al Sheeb","Qatar","Goalkeeper","Qatar"),
    (219,"Abdelkarim Hassan","Qatar","Defender","Qatar"),
    (220,"Karim Boudiaf","Qatar","Midfielder","Qatar"),
    # Jordan
    (221,"Baha Faisal","Jordan","Forward","Jordan"),
    (222,"Musa Al-Taamari","Jordan","Midfielder","Jordan"),
    (223,"Amer Shafi","Jordan","Goalkeeper","Jordan"),
    (224,"Yazan Al-Naimat","Jordan","Forward","Jordan"),
    (225,"Ahmad Hasan","Jordan","Defender","Jordan"),
    # Uzbekistan
    (226,"Eldor Shomurodov","Uzbekistan","Forward","Uzbekistan"),
    (227,"Jaloliddin Masharipov","Uzbekistan","Midfielder","Uzbekistan"),
    (228,"Otajon Iskanderov","Uzbekistan","Goalkeeper","Uzbekistan"),
    (229,"Dostonbek Khamdamov","Uzbekistan","Forward","Uzbekistan"),
    (230,"Jamshid Iskanderov","Uzbekistan","Defender","Uzbekistan"),
    # New Zealand
    (231,"Chris Wood","New Zealand","Forward","New Zealand"),
    (232,"Liberato Cacace","New Zealand","Defender","New Zealand"),
    (233,"Stefan Marinovic","New Zealand","Goalkeeper","New Zealand"),
    (234,"Elijah Just","New Zealand","Midfielder","New Zealand"),
    (235,"Matthew Garbett","New Zealand","Midfielder","New Zealand"),
]


def send_tx(fn, gas=300000):
    nonce = w3.eth.get_transaction_count(WALLET, "pending")
    tx = fn.build_transaction({
        "from": WALLET, "nonce": nonce,
        "gas": gas, "gasPrice": w3.eth.gas_price, "chainId": CHAIN_ID
    })
    signed = w3.eth.account.sign_transaction(tx, PRIVATE_KEY)
    tx_hash = w3.eth.send_raw_transaction(signed.raw_transaction)
    receipt = w3.eth.wait_for_transaction_receipt(tx_hash, timeout=60)
    return tx_hash.hex(), receipt["status"] == 1


if __name__ == "__main__":
    print(f"Registering {len(PLAYERS)} players onchain...")
    success = 0
    for player_id, name, team, position, nationality in PLAYERS:
        try:
            tx, ok = send_tx(card.functions.registerPlayer(
                player_id, name, team, position, nationality
            ))
            status = "OK" if ok else "FAILED"
            print(f"  [{player_id}] {name} ({team}): {status}")
            if ok:
                success += 1
            time.sleep(0.5)  # avoid nonce issues
        except Exception as e:
            print(f"  [{player_id}] {name}: ERROR - {e}")

    print(f"\nDone: {success}/{len(PLAYERS)} registered")
