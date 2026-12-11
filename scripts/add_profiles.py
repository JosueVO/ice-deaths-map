"""Write a short profile and its source into deaths.csv for every person.

Usage: python3 -I add_profiles.py <deaths.csv>
"""
import csv
import sys

G25 = "https://www.theguardian.com/us-news/ng-interactive/2026/jan/04/ice-2025-deaths-timeline"
G26 = "https://www.aol.com/news/eight-people-died-hands-ice-130012802.html"
NONE = "No family statement or profile of his life could be found."

P = {
    "Genry Donaldo Ruiz Guillen": ("Came to the U.S. from Honduras in 2023 and worked in construction. His body was sent home to Honduras, where his family buried him.",
        "https://www.tunota.com/honduras-hoy/migrante-hondureno-murio-manos-custodia-ice-madre-declaraciones-2025-03-28"),
    "Serawit Gezahegn Dejene": ("An asylum seeker from Ethiopia who crossed into Arizona in August 2024. An immigration judge had given him more time to file his asylum case. " + NONE,
        "https://ice.gov/news/releases/ethiopian-national-ice-custody-passes-away-phoenix-area-hospital"),
    "Maksym Chernyak": ('Fled Kyiv with his longtime partner during the war in Ukraine. She described him as "kind and warm-hearted."', G25),
    "Juan Alexis Tineo Martinez": ("From the Dominican Republic, he was taken into custody after the boat he was on was stopped at sea, according to ICE. " + NONE,
        "https://ice.gov/news/releases/dominican-national-passes-away-centro-medico-hospital-san-juan-after-narcoticshuman"),
    "Ruben Ray Martinez": ("A U.S. citizen from San Antonio who had just turned 23. His mother, Rachel Reyes, said he planned to enroll in trade school to become a mechanic and had found an apartment he liked.",
        "https://www.npr.org/2026/04/15/nx-s1-5782114/ice-shooting-texas-ruben-ray-martinez-mother"),
    "Brayan Rayo Garzon": ("Came to St. Louis from Colombia with his family in November 2023. His mother said he loved riding his motorcycle, watching soccer, and sledding after a fresh snowfall.", G25),
    "Nhon Ngoc Nguyen": ('Came to the U.S. from Vietnam as a refugee in 1983 and later moved to Albuquerque to rebuild his life. His lawyer said he had a loving partner and a huge community of friends: "He was kind."', G25),
    "Marie Ange Blaise": ("A mother from Haiti. Her son, Kervens, spoke with her by phone hours before she died; she told him she could not get a doctor to see her.",
        "https://www.wlrn.org/immigration/2025-08-01/haitian-ice-death-broward-blaise"),
    "Abelardo Avellaneda Delgado": ('From El Huariche, Mexico, he spent nearly 40 years in the U.S., raising a large family and working on tobacco and vegetable farms. His son said, "He was a great-grandfather."', G25),
    "Jesus Molina Veya": ("From Mexico, he first came to the U.S. by 1999, according to ICE. " + NONE,
        "https://www.ice.gov/news/releases/ice-detainee-death-atlanta"),
    "Johnny Noviello": ("Moved from Quebec to Florida with his family in 1988 and spent most of his life there. His father said he worked at a Dollar Tree, loved the beach and playing pool, and made regular trips to see family in Montreal.", G25),
    "Isidro Perez": ('Came from Cuba in 1966 at 16, worked as a mechanic and fisherman, and lived on a houseboat off Key Largo with his dogs. His stepdaughter said he rebuilt his life after prison: "We\'re all humans, you know, we make mistakes, but we remake ourselves."',
        "https://www.spokesman.com/stories/2025/jul/01/a-cuban-dad-did-time-for-a-marijuana-bust-40-years/"),
    "Jaime Alanis": ("From Huajúmbaro, Michoacán, Mexico, he had worked at Glass House Farms for 10 years. He leaves behind a wife and daughter.",
        "https://lataco.com/mexico-suing-ice"),
    "Tien Xuan Phan": ("From Vietnam, he came to the U.S. in 1990 and became a lawful permanent resident in 1999. He lived outside detention under ICE supervision from 2012 until he was detained in June 2025. His family came to the hospital before he died. " + NONE,
        "https://www.ice.gov/doclib/foia/reports/ddrPhanTienXuan.pdf"),
    "Chaofeng Ge": ("Born in Luoyang, China, he worked construction, then settled in Queens as a delivery driver and practiced English by writing out scripture and short stories. He is survived by his parents and four siblings in China.", G25),
    "Roberto Carlos Montoya Valdez": ("Grew up in Jutiapa, Guatemala, where he repaired cellphones, raised goats for milk and cheese, and trained young people to box. In California he waited outside the Monrovia Home Depot each morning, hoping to be hired for the day.",
        "https://www.ncronline.org/news/activists-and-family-members-lament-lives-lost-after-federal-agent-raids"),
    "Lorenzo Antonio Batrez Vargas": ('Brought to the U.S. from Mexico at age 5, he was a DACA recipient. Friends and family called him "Lenchito."', G25),
    "Oscar Rascon Duarte": ("Came to the U.S. from Mexico in 1976. " + NONE,
        "https://www.ice.gov/news/releases/ice-detainee-passes-away-banner-desert-medical-center-arizona"),
    "Silverio Villegas González": ("A line cook who left a small village in Mexico for work and was raising two young sons in Franklin Park. Family and coworkers said he took the boys to the library three times a week, played Lego with them, and banned phones at the dinner table.",
        "https://www.rnz.co.nz/news/world/575704/chicago-ice-crackdown-s-first-casualty-father-of-two-had-built-quiet-life-in-us"),
    "Santos Reyes Banegas": ("A construction worker from Honduras and the father of two daughters, one living in the U.S. and one in Honduras.", G25),
    "Ismael Ayala Uribe": ("Came from Mexico at age 5 and grew up in Westminster and Huntington Beach, California. He studied graphic design, worked at a cleaning-supplies factory and car washes, loved music, and often helped his sister, a single mother, with child care.", G25),
    "Norlan Guzman Fuentes": ('Mowed lawns and trimmed trees for a living and liked fishing around Dallas-Fort Worth. He is survived by his partner, Berenice Prieto, and four children; she said, "We had just bought our first home together."', G25),
    "Huabing Xie": ("From China, he was arrested in Indio, California, in September 2025. ICE never released his age. " + NONE,
        "https://laist.com/news/immigrant-dies-in-ice-custody-imperial-valley-california"),
    "Miguel Angel Garcia Hernandez": ('Born in San Luis Potosí, Mexico, he lived in the Dallas area for nearly two decades, painting and remodeling homes. His wife said he was "a very present father" and "very goofy, you almost always saw him laughing, joking or singing."', G25),
    "Leo Cruz Silva": ('Likely came to the U.S. from Mexico as a child. At a vigil outside the jail where he died, a mourner said, "He was a person, he was a brother, he was a son."', G25),
    "Hasan Ali Moh'd Saleh": ("Came to the U.S. from Jordan in 1994 and managed a convenience store in Fort Lauderdale.", G25),
    "Gabriel Garcia Aviles": ('Lived in the U.S. for 30 years and was a father of two and grandfather of three. His daughter, who talked with him every day, said he was "always happy and loved bikes."', G25),
    "Josué Castro Rivera": ('Was on his way to a gardening job and worked to help support his family in Honduras. His brother said, "He had a very good heart."', G25),
    "Kai Yin Wong": ("Came to the U.S. from China as a permanent resident in 1970. " + NONE, G25),
    "Francisco Gaspar Andres": ("He and his wife of 25 years, Lucía Pedro Juan, ran a plant nursery outside Miami for a decade and raised four daughters. She called him a hard-working husband who fought to provide for their family.", G25),
    "Pete Sumalo Montejo": ("Came to the U.S. from the Philippines as a permanent resident in 1962. " + NONE, G25),
    "Shiraz Fatehali Sachwani": ("From Pakistan, he first came to the U.S. on a visitor visa in 1996. " + NONE, G25),
    "Jean Wilson Brutus": ('Came to the U.S. from Haiti in 2023 seeking asylum. His cousin said, "He was like a loved one, that we all loved, he was like a brother."', G25),
    "Delvin Francisco Rodriguez": ("A Nicaraguan man living in Colorado. Voces Unidas, a Colorado group that helped him hire a lawyer, said he had agreed to return to Nicaragua the month he was arrested and had been in touch with his mother.",
        "https://mississippitoday.org/2026/04/10/a-man-died-in-a-mississippi-ice-facility-do-we-know-everything-we-need-to-know/"),
    "Fouad Saeed Abdulkadir": ('An imam at the Islamic Center of Northeast Ohio who received his green card in 2018. Community members said he "spent his life selflessly caring for others, nurturing our children with the wisdom of the Qur\'an."', G25),
    "Nenko Stanev Gantchev": ('Came to the U.S. from Bulgaria in 1995. His wife, a U.S. citizen, described him as a man who "lived here for 30 years, worked hard, paid taxes."', G25),
    "Geraldo Lunas Campos": ("A father of four from Cuba who had lived in the U.S. for about 30 years.", G26),
    "Luis Gustavo Nunez Caceres": ('From Honduras. His brother wrote, "My brother was a person full of life and hope, always fighting for his wellbeing and that of our family."', G26),
    "Luis Beltran Yanez Cruz": ("A house painter from Santa Rita, Yoro, Honduras, who had lived in the U.S. for 26 years, most recently in New Jersey. He leaves behind three children and six grandchildren.",
        "https://americancommunitymedia.org/immigration/family-mourns-as-deaths-under-ice-custody-continue-to-rise/"),
    "Renée Good": ('A poet, writer, and mother of three who studied creative writing at Old Dominion University and had moved to Minneapolis from Kansas City. Her mother said, "Renee was one of the kindest people I\'ve ever known."', G26),
    "Parady La": ('Raised in the U.S., he lived in Upper Darby, outside Philadelphia. His nephew Michael remembered summers when Parady drove two hours to bring him to Philadelphia and called him "like a father figure."',
        "https://whyy.org/articles/parady-la-upper-day-ice-custody-death/"),
    "Heber Sanchez Dominguez": ("A husband and father of two from Las Choapas, Veracruz, Mexico, who, like many workers from his town, came north to earn a living. His mother, Catalina, is 102.",
        "https://www.unotv.com/estados/veracruz/exigen-justicia-por-veracruzano-que-murio-bajo-custodia-de-ice-en-georgia/"),
    "Victor Manuel Diaz": ('Came to the U.S. from Nicaragua in 2024 and was working in Coon Rapids, Minnesota. He had two sons, ages 10 and 15. His brother Jairo said, "He was a person with a lot of strength who wanted to work hard, and who wanted to help his children."',
        "https://sahanjournal.com/immigration/nicaraguan-family-minnesota-ice-custody-death-texas-detainee"),
    "Alex Pretti": ('An ICU nurse who cared for veterans at the Minneapolis VA hospital. His mother said he was an outdoorsman who "took his dog everywhere he went."',
        "https://www.boston.com/news/national-news/2026/01/24/alex-pretti/"),
    "Lorth Sim": ("Came to the U.S. from Cambodia as a refugee in 1983 and became a permanent resident in 1986. " + NONE,
        "https://www.irishtimes.com/world/us/2026/02/18/cambodian-national-dies-in-ice-custody-in-us-state-of-indiana/"),
    "Jairo Garcia Hernandez": ("From Guatemala, he first came to the U.S. in 2021, according to ICE. " + NONE,
        "https://www.spokesman.com/stories/2026/feb/27/guatemalan-detainee-being-held-in-miami-dies-while"),
    "Alberto Gutierrez Reyes": ("Born in Veracruz, Mexico, he came to the U.S. in 2001 and earned a living in construction. He was married to Patricia Martínez.",
        "https://americancommunitymedia.org/immigration/mexican-immigrant-dies-in-adelanto-ice-detention-center/"),
    "Pejman Karshenas Najafabadi": ("Came to the U.S. from Iran as a permanent resident in 1991. " + NONE,
        "https://truthout.org/articles/iranian-dies-in-ice-custody-as-trump-administration-bombs-iran/"),
    "Emmanuel Damas": ('Came to Dorchester, in Boston, from Arcahaie, Haiti, in 2024 through a humanitarian parole program. His brother Presly called him "an ordinary man" who was devoted to his children, his mother, and his siblings, worked hard, and enjoyed a beer with friends and family after work.',
        "https://www.dotnews.com/?p=76013"),
    "Mohammad Nazeer Paktiawal": ('Fought alongside U.S. forces in Afghanistan, his family said. A father of six, he worked at a halal market and bakery in Richardson, Texas; his family called him a "loving husband and father."',
        "https://www.aljazeera.com/news/2026/3/16/outrage-as-afghan-asylum-seeker-who-fought-alongside-us-dies-in-ice-custody"),
    "Royer Perez Jimenez": ('A 19-year-old from San Juan Chamula, in Chiapas, Mexico. Hundreds of people came to his burial, where his family said of the charges that led to his detention, "They fabricated a crime."',
        "https://www.cbsnews.com/news/mexican-teen-died-ice-custody-funeral-denounce-charges"),
    "Jose Guadalupe Ramos Solano": ("From Guanajuato, Mexico, he lived in Los Angeles with his wife, Antonia Tovar, and was the father of two U.S.-born children.",
        "https://laopinion.com/?p=4073665"),
    "Tuan Van Bui": ("A child of the Vietnam War, he came to Philadelphia in 1990 under a program for Amerasian youth, the children of American fathers. His family buried him in Fernwood Cemetery outside Philadelphia.",
        "https://www.inquirer.com/opinion/tuan-van-bui-ice-custody-death-20260611.html"),
    "Alejandro Cabrera Clemente": ("From Valle de Santiago, Guanajuato, Mexico, he had lived in the U.S. for more than 20 years. " + NONE,
        "https://www.nmas.com.mx/sociedad/migracion/muere-otro-migrante-guanajuatense-en-custodia-de-autoridades-de-inmigracion-de-estados-unidos-era-de-valle-de-santiago/"),
    "Aled Damien Carbonell Betancourt": ("From Las Tunas, Cuba, where his parents, Yusmela Betancourt and Aled Carbonell, still live. Because they could not travel to the U.S., his family raised money to cremate him and send his ashes home.",
        "https://www.cubaheadlines.com/articles/328324"),
    "Denny Adan Gonzalez": ("Came to the U.S. from Cuba in 2019. His family has been trying to bring his remains home to Cuba.",
        "https://www.cubaheadlines.com/articles/328540"),
    "Mamuka Artmeladze": ("Came to the U.S. from the country of Georgia in 2022. " + NONE,
        "https://www.bangordailynews.com/2026/06/08/nation/ice-facility-in-louisiana-reports-its-second-detainee-death-in-less-than-2-months/"),
    "Felix Alcorta Rodriguez": ("From Mexico. ICE has not said when he came to the U.S. " + NONE,
        "https://www.texastribune.org/2026/06/24/ice-detention-webb-county-laredo/"),
    "Adrian Andreas Florian": ("From Germany. At 85, he is the oldest person on this map. " + NONE,
        "https://www.democracynow.org/2026/7/8/headlines/85_year_old_german_national_becomes_21st_to_die_in_ice_custody_this_year"),
    "Lorenzo Salgado Araujo": ('His son Ronaldo said he was a hard-working family man who "never wanted his name to be known by anyone outside of his family." "You [could] find him every evening after work, resting on his porch, listening to music, petting his dog," Ronaldo said.',
        "https://texasstandard.org/stories/ice-shooting-houston-araujo-family/"),
    "Jesus Manuel Arenas Silva": ('A Venezuelan man who lived with family in Dallas, Georgia. His sister, Sonimar, said, "My brother\'s death is irreparable."',
        "https://lapatilla.com/2026/07/19/familia-de-venezolano-fallecido-bajo-custodia-de-ice-reclamo-mala-atencion-medica/"),
    "Johan Sebastián Durán Guerrero": ('From Colombia. His partner, Karolina Rojas, remembered him as a tireless worker "who couldn\'t stand sitting still" and a father whose greatest joy was their 3-year-old daughter, whom he called his "gordita."',
        "https://www.boston.com/news/local-news/2026/07/17/maine-ice-victim-relentlessly-pursued-better-life-loved-ones-say/"),
    "Juan Jairo Coronilla Durán": ("From San Luis de la Paz, Guanajuato, Mexico, he was visiting family and friends in the U.S. on a tourist visa and had gone to Florida to enjoy the beaches. He was the father of a 7-year-old boy and a 7-month-old girl.",
        "https://www.nbcmiami.com/news/local/mexican-man-killed-after-ice-encounter-in-florida-was-on-vacation-officials-sa/3837162/"),
    "Edvin Jovanny Lopez Cornejo": ('Lived in New Jersey for about 20 years. His family said, "He was an excellent son. He had a little girl and he was a good father."',
        "https://abc7ny.com/post/delaney-hall-migrant-death-family-39-year-old-man-died-newark-immigration-center-demands-justice/19624430/"),
    "Lian Yong Wei": ("From China, he was living in the Northern Mariana Islands, a U.S. territory. " + NONE,
        "https://www.pbs.org/newshour/world/china-presses-u-s-for-answers-after-a-man-dies-hours-after-entering-ice-custody"),
    "Carlos Josué Marchena": ("From Costa Rica, he worked as a ride-service driver and had four children, his sister Franciny said.",
        "https://www.ksat.com/health/2026/09/22/costa-rican-man-complained-of-lack-of-care-for-diabetes-before-his-death-in-ice-custody-family-says/"),
    "Mario David Coronado Juárez": ('A husband and father of three who worked construction in Grand Rapids for more than five years, sending money home to Guatemala and calling his family every day. His wife said, "He liked to work. He would wake up early to do his job."',
        "https://www.fox17online.com/news/local-news/grand-rapids/he-was-a-good-father-wife-remembers-husband-killed-in-car-crash-after-attempted-traffic-stop-by-ice"),
    "Julian Curo Churata": ('Lived in Laurel, Maryland, for about 17 years, where he worked as a handyman building decks and played soccer and volleyball. He was remembered as "hardworking" and "honorable" and dedicated to his family.',
        "https://thebanner.com/community/local-news/laurel-father-louisiana-ice-3INCG2HCMVCLPLUZW3RB62RQ54/"),
    "Emiliano Andrade Covarrubias": ("A green card holder who lived in Dallas for decades, painted apartments and townhomes, and raised three U.S.-born children. His daughter, Estefani, said he was building a house in Mexico and planned to return.",
        "https://www.texastribune.org/2026/10/19/texas-permanent-resident-ice-death-laredo-green-card/"),
    "Luis Sandoval": ("From El Salvador, he was detained in Newark, New Jersey, in October 2026. " + NONE,
        "https://www.ajc.com/news/2026/10/ice-detainee-apparent-suicide-folkston/"),
    "Guillermo Pascual Verganza": ('From Guatemala. His relatives in San Diego County set up an ofrenda for him in their backyard for Día de Muertos, with flowers, candles, and his photo. ICE first released a different name; his niece said, "There is his name, Guillermo Pascual."',
        "https://www.kpbs.org/news/racial-justice-social-equity/2026/10/28/family-of-man-who-died-at-otay-mesa-detention-center-says-ice-misidentified-him-refute-criminal-history"),
    "Fran Gregory Portillo Zapata": ("From Venezuela. His sister, Lis Rocío Portillo Zapata, has said he was in good health and that his only known medical condition was asthma.",
        "https://www.ntn24.com/noticias-actualidad/niegan-que-venezolano-fallecido-bajo-custodia-del-ice-sufriera-enfermedades-terminales-664877"),
}

def main(path):
    with open(path, newline="", encoding="utf-8") as f:
        r = csv.DictReader(f)
        fields, rows = r.fieldnames, list(r)
    names = {row["name"] for row in rows}
    missing = sorted(names - P.keys())
    extra = sorted(P.keys() - names)
    for row in rows:
        if row["name"] in P:
            row["profile"], row["profile_source"] = P[row["name"]]
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)
    print("profiles written:", sum(1 for row in rows if row["profile"]), "of", len(rows))
    print("no profile:", missing, "| unmatched names:", extra)
    bad = [k for k, (t, s) in P.items() if "—" in t or "–" in t]
    print("dashes:", bad, "| longest:", max(len(t) for t, s in P.values()), "chars")

if __name__ == "__main__":
    main(sys.argv[1])
