from sqlalchemy.orm import Session
from .security import get_password_hash
from ..models.models import (
    Crop,
    KnowledgeSource,
    ManagementRecommendation,
    ModelVersion,
    PestClass,
    PestInformation,
    User,
    UserProfile,
)

CROPS_SEED = [
    # Cereals & Millets
    ("Rice", "Oryza sativa", "Kharif / Rabi", "Staple cereal crop; major host for planthoppers, stem borers, and leaf folders."),
    ("Wheat", "Triticum aestivum", "Rabi", "Major winter cereal crop; monitor for aphids, termites, and armyworms."),
    ("Maize", "Zea mays", "Kharif / Rabi", "Cereal crop highly susceptible to Fall Armyworm (Spodoptera frugiperda)."),
    ("Sorghum (Jowar)", "Sorghum bicolor", "Kharif / Rabi", "Drought-tolerant millet; watch for shoot fly, stem borer, and midge."),
    ("Pearl Millet (Bajra)", "Pennisetum glaucum", "Kharif", "Hardy dryland cereal affected by stem borers and hairy caterpillars."),
    ("Finger Millet (Ragi)", "Eleusine coracana", "Kharif / Rabi", "Nutrient-rich millet vulnerable to pink borer and aphids."),
    ("Barley", "Hordeum vulgare", "Rabi", "Cereal crop affected by aphids and cutworms."),
    # Pulses & Legumes
    ("Pulses", "Cajanus cajan / Vigna spp.", "Kharif / Rabi", "Legume crops attacked by Helicoverpa armigera, pod borers, and aphids."),
    ("Pigeon Pea (Red Gram)", "Cajanus cajan", "Kharif", "Major pulse crop vulnerable to pod borer and pod fly."),
    ("Chickpea (Bengal Gram)", "Cicer arietinum", "Rabi", "Winter pulse crop commonly affected by Helicoverpa armigera."),
    ("Green Gram (Moong)", "Vigna radiata", "Kharif / Summer", "Short-duration legume attacked by whiteflies, thrips, and aphids."),
    ("Black Gram (Urad)", "Vigna mungo", "Kharif / Rabi", "Pulse crop affected by sucking pests and defoliators."),
    ("Soybean", "Glycine max", "Kharif", "Oilseed-legume crop affected by girdle beetle, whitefly, and Spodoptera."),
    # Oilseeds
    ("Groundnut", "Arachis hypogaea", "Kharif / Summer", "Oilseed crop affected by sucking pests, thrips, and defoliators."),
    ("Mustard / Rapeseed", "Brassica juncea", "Rabi", "Oilseed crop frequently attacked by mustard aphid and sawfly."),
    ("Sunflower", "Helianthus annuus", "Kharif / Rabi", "Oilseed crop affected by capitulum borer and sucking pests."),
    ("Sesame (Til)", "Sesamum indicum", "Kharif / Summer", "Oilseed crop affected by leaf webber and gall fly."),
    ("Castor", "Ricinus communis", "Kharif", "Industrial oilseed affected by semilooper and capsule borer."),
    # Fibre & Cash Crops
    ("Cotton", "Gossypium hirsutum", "Kharif", "Major fibre crop; vulnerable to bollworms, whiteflies, aphids, and red cotton bugs."),
    ("Sugarcane", "Saccharum officinarum", "Annual", "Cash crop affected by early shoot borer, top borer, and pyrilla."),
    ("Jute", "Corchorus spp.", "Kharif", "Fibre crop affected by stem weevil and Bihar hairy caterpillar."),
    ("Tobacco", "Nicotiana tabacum", "Rabi", "Commercial crop affected by caterpillar, whitefly, and aphids."),
    # Vegetables
    ("Tomato", "Solanum lycopersicum", "Rabi / Summer", "Horticultural crop affected by fruit borers, whiteflies, and thrips."),
    ("Onion", "Allium cepa", "Rabi / Kharif", "Bulb crop primarily affected by Onion Thrips (Thrips tabaci)."),
    ("Potato", "Solanum tuberosum", "Rabi", "Tuber crop vulnerable to tuber moth, aphids, and whitefly."),
    ("Brinjal (Eggplant)", "Solanum melongena", "All Seasons", "Vegetable crop affected by shoot and fruit borer and jassids."),
    ("Okra (Bhindi)", "Abelmoschus esculentus", "Kharif / Summer", "Vegetable crop attacked by shoot borer, whitefly, and aphids."),
    ("Cabbage", "Brassica oleracea", "Rabi", "Crucifer crop heavily damaged by Diamondback Moth (Plutella xylostella)."),
    ("Cauliflower", "Brassica oleracea var. botrytis", "Rabi", "Crucifer crop attacked by Diamondback Moth and aphids."),
    ("Chilli", "Capsicum annuum", "Kharif / Rabi", "Spice/vegetable crop commonly damaged by thrips, aphids, and pod borers."),
    ("Cucumber", "Cucumis sativus", "Summer / Kharif", "Cucurbit crop affected by fruit fly and red pumpkin beetle."),
    ("Bitter Gourd", "Momordica charantia", "Summer / Kharif", "Vine crop vulnerable to melon fruit fly and whiteflies."),
    # Fruits & Orchards
    ("Mango", "Mangifera indica", "Perennial Orchard", "Fruit orchard affected by mango hopper, mealybug, and fruit fly."),
    ("Banana", "Musa spp.", "Perennial", "Fruit crop affected by pseudostem weevil, rhizome weevil, and aphids."),
    ("Citrus (Lemon/Orange)", "Citrus spp.", "Perennial Orchard", "Orchard crop affected by citrus psylla, leaf miner, and whitefly."),
    ("Grapes", "Vitis vinifera", "Perennial", "Vineyard crop affected by thrips, flea beetle, and mealybug."),
    ("Pomegranate", "Punica granatum", "Perennial Orchard", "Fruit crop affected by fruit borer and thrips."),
    ("Papaya", "Carica papaya", "Perennial", "Fruit crop affected by papaya mealybug and whitefly."),
    ("Guava", "Psidium guajava", "Perennial Orchard", "Fruit crop affected by fruit fly and bark-eating caterpillar."),
    ("Watermelon", "Citrullus lanatus", "Summer", "Vine fruit crop affected by thrips, aphids, and fruit fly."),
    # Spices & Plantation
    ("Turmeric", "Curcuma longa", "Kharif", "Spice crop affected by shoot borer and leaf blotch vectors."),
    ("Ginger", "Zingiber officinale", "Kharif", "Rhizome spice crop affected by shoot borer and scales."),
    ("Garlic", "Allium sativum", "Rabi", "Bulb spice crop affected by thrips and mites."),
    ("Coriander", "Coriandrum sativum", "Rabi", "Seed spice affected by aphids and whitefly."),
    ("Cumin", "Cuminum cyminum", "Rabi", "Seed spice affected by aphids and thrips."),
    ("Tea", "Camellia sinensis", "Perennial Plantation", "Plantation crop affected by tea mosquito bug and thrips."),
    ("Coffee", "Coffea arabica / canephora", "Perennial Plantation", "Plantation crop affected by coffee berry borer and white stem borer."),
    ("Coconut", "Cocos nucifera", "Perennial Plantation", "Palm crop affected by rhinoceros beetle and red palm weevil."),
    ("Arecanut", "Areca catechu", "Perennial Plantation", "Plantation palm affected by spindle bug and root grub."),
    # Flowers & Fodder
    ("Marigold", "Tagetes erecta", "All Seasons", "Flower & trap crop; monitor for bud borer and spider mites."),
    ("Rose", "Rosa spp.", "Perennial", "Ornamental crop affected by thrips, aphids, and scale insects."),
    ("Jasmine", "Jasminum spp.", "Perennial", "Flower crop affected by budworm and gall midge."),
    ("Fodder Sorghum", "Sorghum bicolor", "Kharif / Summer", "Forage crop affected by shoot fly and stem borer."),
    ("Lucerne (Alfalfa)", "Medicago sativa", "Rabi / Perennial", "Legume fodder crop affected by aphids and weevil."),
]

PESTS_SEED = [
    {
        "class_index": 0,
        "common_name": "Fall Armyworm",
        "scientific_name": "Spodoptera frugiperda",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Maize", "Rice"],
        "ident": "Larvae have a characteristic inverted 'Y' marking on the head capsule and four dark spots arranged in a square on the eighth abdominal segment.",
        "life_cycle": "Egg (2-3 days) -> Larva (14-21 days, 6 instars) -> Pupa in soil (8-12 days) -> Adult nocturnal moth (10-14 days).",
        "damage": "Voracious defoliation of whorl leaves, ragged windowpane feeding, and damage to developing cobs.",
        "symptoms": "Ragged holes in leaves, moist sawdust-like frass in the maize whorl.",
        "monitoring": "Install pheromone traps (5/acre) and scout whorls weekly for egg masses and early-instar larvae.",
        "etl": "10% infested whorls in vegetative stage or 1 egg mass/m row (ICAR-IIMR guideline).",
        "preventive": ["Early synchronous sowing", "Deep summer ploughing to expose pupae", "Intercropping with legumes (cowpea/desmodium)"],
        "cultural": ["Apply sand + lime (9:1) or dry soil into maize whorls", "Remove and destroy egg masses"],
        "mechanical": ["Hand-picking larvae in small plots", "Erect bird perches (10-15/acre)"],
        "biological": ["Release Trichogramma pretiosum @ 50,000 eggs/ha", "Spray Metarhizium rileyi or Bacillus thuringiensis (Bt) var. kurstaki"],
        "source": "ICAR-Indian Institute of Maize Research (IIMR) & NIPHM IPM Package",
    },
    {
        "class_index": 1,
        "common_name": "Cotton Bollworm",
        "scientific_name": "Helicoverpa armigera",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Cotton", "Tomato", "Pulses", "Chilli"],
        "ident": "Larvae vary in colour (green, brown, pinkish) with wavy longitudinal lateral stripes and sparse hairs.",
        "life_cycle": "Egg (3-4 days) -> Larva (14-20 days) -> Pupa in soil (10-14 days) -> Adult moth (7-14 days).",
        "damage": "Bores into squares, flowers, bolls, tomato fruits, and pulse pods.",
        "symptoms": "Clean circular bore holes in bolls/pods with larval head inside and faecal pellets outside; flared squares.",
        "monitoring": "Pheromone traps (5/ha) and weekly visual scouting of 20 randomly selected plants.",
        "etl": "1 larva per plant or 5-10% damaged squares/bolls (CICR Nagpur).",
        "preventive": ["Avoid continuous monocropping", "Grow trap crops like marigold on borders", "Deep ploughing after harvest"],
        "cultural": ["Clip terminal shoots at 80-90 DAS in cotton to reduce oviposition", "Balanced nitrogen fertilization"],
        "mechanical": ["Hand-pick grown-up larvae", "Install bird perches"],
        "biological": ["HaNPV (Helicoverpa armigera Nuclear Polyhedrosis Virus) @ 250 LE/ha", "Release Chrysoperla zastrowi sillemi"],
        "source": "ICAR-Central Institute for Cotton Research (CICR)",
    },
    {
        "class_index": 2,
        "common_name": "Brown Planthopper",
        "scientific_name": "Nilaparvata lugens",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Rice"],
        "ident": "Small, brownish wedge-shaped hopper congregating at the base of rice tillers just above water level.",
        "life_cycle": "Egg in leaf sheath (6-9 days) -> Nymph (12-15 days, 5 instars) -> Adult macropterous/brachypterous (10-20 days).",
        "damage": "Sucks phloem sap from plant base, causing rapid drying and 'hopper burn'.",
        "symptoms": "Yellowing of lower leaves progressing to brown circular patches ('hopper burn') in the field.",
        "monitoring": "Tap rice hills gently and count hoppers falling onto water or sticky board.",
        "etl": "5-10 hoppers per hill at vegetative stage; 10-15 per hill at booting/heading (ICAR-IIRR).",
        "preventive": ["Use resistant/tolerant rice varieties", "Provide 30 cm alleyways every 2 m for aeration"],
        "cultural": ["Alternate wetting and drying (drain standing water for 3-4 days)", "Avoid excessive nitrogen"],
        "mechanical": ["Light traps for monitoring adult migration"],
        "biological": ["Conserve mirid bugs (Cyrtorhinus lividipennis) and wolf spiders", "Neem seed kernel extract (NSKE 5%)"],
        "source": "ICAR-Indian Institute of Rice Research (IIRR)",
    },
    {
        "class_index": 3,
        "common_name": "Whitefly",
        "scientific_name": "Bemisia tabaci",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Cotton", "Tomato", "Chilli"],
        "ident": "Tiny (1 mm) moth-like insect with powdery white wings held roof-like over a pale yellow body.",
        "life_cycle": "Egg (5-7 days) -> 4 nymphal instars (10-14 days) -> Puparium -> Adult (10-20 days).",
        "damage": "Sap sucking weakens plants, honeydew causes sooty mould, and transmits Leaf Curl Virus.",
        "symptoms": "Upward curling and yellowing of leaves, sticky honeydew, black sooty mould on foliage.",
        "monitoring": "Yellow sticky traps (10-12/acre) and underside leaf inspection.",
        "etl": "6-8 adults per leaf in cotton (CICR).",
        "preventive": ["Remove weed hosts like Abutilon and Parthenium", "Sow border barrier crops (maize/sorghum)"],
        "cultural": ["Avoid late sowing and excessive urea", "Reflective mulch in vegetable nurseries"],
        "mechanical": ["Yellow sticky traps for mass trapping"],
        "biological": ["Conserve Encarsia formosa and ladybird beetles", "Spray Beauveria bassiana or neem oil"],
        "source": "ICAR-CICR & IIHR IPM Guidelines",
    },
    {
        "class_index": 4,
        "common_name": "Cotton Aphid",
        "scientific_name": "Aphis gossypii",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Cotton", "Chilli", "Groundnut", "Pulses"],
        "ident": "Soft-bodied pear-shaped insect (yellowish-green to dark green) with pair of dark cornicles on abdomen.",
        "life_cycle": "Parthenogenetic reproduction; nymphs mature in 5-7 days allowing rapid colony build-up.",
        "damage": "Sucks sap from tender shoots and undersides of leaves; transmits viral diseases.",
        "symptoms": "Downward cupping/crinkling of young leaves, stunted growth, ants tending colonies, sooty mould.",
        "monitoring": "Inspect 20 random terminal shoots per acre weekly.",
        "etl": "10-15% infested plants or 15-20 aphids per leaf.",
        "preventive": ["Seed treatment with recommended bio-agents", "Maintain field sanitation"],
        "cultural": ["Avoid water stress and excess nitrogen"],
        "mechanical": ["Prune heavily infested shoots", "Yellow sticky traps for winged alates"],
        "biological": ["Conserve Coccinella septempunctata (ladybird) and hoverfly larvae", "Spray Lecanicillium lecanii"],
        "source": "NIPHM & State Agricultural University IPM",
    },
    {
        "class_index": 5,
        "common_name": "Rice Yellow Stem Borer",
        "scientific_name": "Scirpophaga incertulas",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Rice"],
        "ident": "Female moth is straw-yellow with a distinct black spot on each forewing; larva is pale yellow-white inside stem.",
        "life_cycle": "Egg mass covered with buff hairs (6-8 days) -> Larva in stem (25-30 days) -> Pupa in stubble (7-10 days).",
        "damage": "Larvae bore into rice tillers cutting off nutrient supply.",
        "symptoms": "'Dead heart' in vegetative stage (central shoot dries and pulls out easily); 'White ear' (empty white panicles) at reproductive stage.",
        "monitoring": "Pheromone traps (5/ha) and weekly count of dead hearts.",
        "etl": "5% dead hearts or 1 egg mass/m2 (ICAR-IIRR).",
        "preventive": ["Clip seedling leaf tips before transplanting to remove egg masses", "Harvest close to ground and plough stubble"],
        "cultural": ["Synchronous planting in the village", "Avoid high nitrogen doses"],
        "mechanical": ["Collect and destroy egg masses in nursery"],
        "biological": ["Release Trichogramma japonicum @ 50,000/ha 3 times at weekly intervals"],
        "source": "ICAR-IIRR Rice IPM",
    },
    {
        "class_index": 6,
        "common_name": "Diamondback Moth",
        "scientific_name": "Plutella xylostella",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Cabbage"],
        "ident": "Small greyish-brown moth with three diamond-shaped pale markings along the back when wings are folded; green wriggling larva.",
        "life_cycle": "Egg (3-5 days) -> Larva (10-14 days) -> Silken cocoon pupa on leaf (5-7 days) -> Adult.",
        "damage": "Larvae scrape leaf epidermis creating translucent windows and holes in cabbage heads.",
        "symptoms": "Windowpane feeding on outer leaves, riddled heads, larvae drop on silk thread when disturbed.",
        "monitoring": "Pheromone traps and scouting 25 plants/acre for larvae.",
        "etl": "2 larvae per plant at seedling/head formation stage (ICAR-IIHR).",
        "preventive": ["Grow Indian mustard as trap crop (2 rows every 25 rows of cabbage)"],
        "cultural": ["Overhead sprinkler irrigation in evening disrupts moth mating"],
        "mechanical": ["Hand-picking larvae in small kitchen gardens"],
        "biological": ["Spray Bacillus thuringiensis (Bt) or NSKE 5%", "Conserve Diadegma semiclausum parasitoid"],
        "source": "ICAR-Indian Institute of Horticultural Research (IIHR)",
    },
    {
        "class_index": 7,
        "common_name": "Onion Thrips",
        "scientific_name": "Thrips tabaci",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Onion", "Chilli", "Cotton"],
        "ident": "Minute (1-1.5 mm) slender yellowish-brown insect with fringed wings.",
        "life_cycle": "Egg inserted in leaf tissue (4-6 days) -> 2 larval instars -> Prepupa/Pupa in soil -> Adult (total 14-21 days).",
        "damage": "Rasps leaf epidermis and sucks exuding sap; vector for Iris Yellow Spot Virus.",
        "symptoms": "Silvery white streaks/blotches on onion leaves, curling and tip drying.",
        "monitoring": "Blue sticky traps and visual check of inner leaf sheaths.",
        "etl": "30 thrips per plant (ICAR-DOGR).",
        "preventive": ["Plant two rows of maize/wheat barrier crop around onion field"],
        "cultural": ["Sprinkler irrigation washes off thrips", "Avoid planting near older infested onion fields"],
        "mechanical": ["Blue sticky traps (15/acre)"],
        "biological": ["Spray Beauveria bassiana or neem oil", "Conserve predatory mites and Orius bugs"],
        "source": "ICAR-Directorate of Onion and Garlic Research (DOGR)",
    },
    {
        "class_index": 8,
        "common_name": "Red Cotton Bug",
        "scientific_name": "Dysdercus koenigii",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Cotton"],
        "ident": "Bright red elongated bug with black diamond/spot markings on membranous forewings and white bands on abdomen.",
        "life_cycle": "Egg in soil cracks (6-8 days) -> 5 nymphal instars (25-35 days) -> Adult.",
        "damage": "Pierces developing bolls and sucks juice from seeds, staining lint yellow/brown.",
        "symptoms": "Stained cotton lint, shrivelled seeds, premature boll opening.",
        "monitoring": "Visual scouting during boll development stage.",
        "etl": "1-2 bugs per plant during boll opening.",
        "preventive": ["Remove alternate malvaceous hosts (okra, Hibiscus) near field"],
        "cultural": ["Timely picking of open bolls", "Ploughing after final harvest"],
        "mechanical": ["Shake bugs into kerosenized water tray in early morning"],
        "biological": ["Conserve reduviid predator Harpactor costalis"],
        "source": "ICAR-CICR Cotton Pest Management",
    },
    {
        "class_index": 9,
        "common_name": "Rice Leaf Folder",
        "scientific_name": "Cnaphalocrocis medinalis",
        "is_supported": True,
        "is_beneficial": False,
        "crops": ["Rice"],
        "ident": "Golden-yellow moth with dark wavy bands across wings; translucent green larva inside folded leaf.",
        "life_cycle": "Egg (4-6 days) -> Larva (15-20 days) -> Pupa in folded leaf (6-8 days) -> Adult.",
        "damage": "Larva folds rice leaf longitudinally and scrapes green chlorophyll inside.",
        "symptoms": "Longitudinal white papery streaks on folded leaves; scorched appearance in severe outbreaks.",
        "monitoring": "Count freshly folded leaves with live larvae per hill.",
        "etl": "10% damaged leaves at vegetative stage or 5% flag leaf damage at flowering (ICAR-IIRR).",
        "preventive": ["Avoid excessive nitrogen and shady bund weeds"],
        "cultural": ["Pass a thorny branch or rope across flooded field to dislodge larvae"],
        "mechanical": ["Clip and destroy folded leaf tips in early infestation"],
        "biological": ["Release Trichogramma chilonis @ 50,000/ha", "Conserve spiders and carabid beetles"],
        "source": "ICAR-IIRR IPM Guidelines",
    },
    # Informational / Beneficial Library-Only Entries (NOT supported YOLO classes)
    {
        "class_index": None,
        "common_name": "Seven-Spotted Ladybird Beetle",
        "scientific_name": "Coccinella septempunctata",
        "is_supported": False,
        "is_beneficial": True,
        "crops": ["Cotton", "Rice", "Maize", "Tomato", "Chilli"],
        "ident": "Dome-shaped orange-red beetle with 7 black spots on elytra; beneficial predator.",
        "life_cycle": "Egg clusters -> Alligator-like spiny larva (voracious aphid predator) -> Pupa -> Adult.",
        "damage": "Beneficial insect — causes zero crop damage. Feeds on aphids, whiteflies, and mites.",
        "symptoms": "Presence indicates natural biological pest suppression.",
        "monitoring": "Count adults and larvae during sucking-pest scouting.",
        "etl": "Conserve! Do not spray broad-spectrum insecticides when ladybirds are abundant.",
        "preventive": ["Maintain flowering border strips for nectar/pollen"],
        "cultural": ["Avoid unnecessary prophylactic sprays"],
        "mechanical": ["None — protect habitat"],
        "biological": ["Keystone natural enemy in Indian agro-ecosystems"],
        "source": "ICAR-NBAIR (National Bureau of Agricultural Insect Resources)",
    },
    {
        "class_index": None,
        "common_name": "Indian Honeybee",
        "scientific_name": "Apis cerana indica",
        "is_supported": False,
        "is_beneficial": True,
        "crops": ["Onion", "Tomato", "Groundnut", "Pulses", "Cotton"],
        "ident": "Medium-sized social bee with dark brown-black body and pale abdominal bands; essential pollinator.",
        "life_cycle": "Colony-dwelling eusocial insect with queen, drones, and worker castes.",
        "damage": "Beneficial pollinator — increases crop yield and seed set.",
        "symptoms": "Active foraging on flowers during morning hours.",
        "monitoring": "Observe foraging activity during flowering.",
        "etl": "Strict pollinator protection: never spray toxic insecticides during bloom.",
        "preventive": ["Schedule any approved interventions in late evening after bee foraging stops"],
        "cultural": ["Maintain diverse flowering flora around field bunds"],
        "mechanical": ["None — protect hives"],
        "biological": ["Essential ecosystem service provider"],
        "source": "ICAR-All India Coordinated Research Project on Honeybees & Pollinators",
    },
]


def seed_database(db: Session) -> None:
    # Seed demo users (one per role) if none exist
    if db.query(User).count() == 0:
        demo_users = [
            ("farmer@agroshield.ai", "Ramesh Reddy (Demo Farmer)", "Farmer@2026!", "farmer", "te"),
            ("expert@agroshield.ai", "Dr. Kavitha Rao (Demo Expert)", "Expert@2026!", "expert", "en"),
            ("researcher@agroshield.ai", "Arjun Sharma (Demo Researcher)", "Research@2026!", "researcher", "en"),
            ("admin@agroshield.ai", "AgroShield Admin (Demo)", "Admin@2026!", "admin", "en"),
        ]
        for email, name, pwd, role, lang in demo_users:
            u = User(
                email=email,
                full_name=name,
                hashed_password=get_password_hash(pwd),
                role=role,
                preferred_language=lang,
            )
            db.add(u)
            db.flush()
            db.add(UserProfile(user_id=u.id, district="Guntur", state="Andhra Pradesh", primary_crops=["Cotton", "Chilli", "Rice"]))

    existing_crop_names = {c.name for c in db.query(Crop).all()}
    for name, sci, season, desc in CROPS_SEED:
        if name not in existing_crop_names:
            db.add(Crop(name=name, scientific_name=sci, season=season, description=desc))

    if db.query(PestClass).count() == 0:
        for item in PESTS_SEED:
            pc = PestClass(
                class_index=item["class_index"],
                common_name=item["common_name"],
                scientific_name=item["scientific_name"],
                is_supported_model_class=item["is_supported"],
                is_beneficial=item["is_beneficial"],
                confidence_threshold=0.55,
                distance_threshold=0.45,
            )
            db.add(pc)
            db.flush()
            db.add(
                PestInformation(
                    pest_class_id=pc.id,
                    affected_crops=item["crops"],
                    identification_characteristics=item["ident"],
                    life_cycle=item["life_cycle"],
                    typical_damage=item["damage"],
                    symptoms=item["symptoms"],
                    monitoring_techniques=item["monitoring"],
                    economic_threshold=item["etl"],
                )
            )
            db.add(
                ManagementRecommendation(
                    pest_class_id=pc.id,
                    preventive_measures=item["preventive"],
                    cultural_control=item["cultural"],
                    mechanical_control=item["mechanical"],
                    biological_control=item["biological"],
                    chemical_control_notes=(
                        "Beneficial species: chemical control strictly contraindicated."
                        if item["is_beneficial"]
                        else "Consult CIB&RC registered labels or an agricultural officer if ETL is exceeded after non-chemical IPM."
                    ),
                    source_reference=item["source"],
                )
            )

    if db.query(ModelVersion).count() == 0:
        db.add(
            ModelVersion(
                version_tag="yolov8n-unknown-aware-v1",
                architecture="YOLOv8n + Prototype Cosine Distance",
                format="PyTorch / ONNX",
                is_active=True,
                notes="Configured for 10 known Indian crop pest classes with confidence + feature-distance unknown rejection.",
            )
        )

    if db.query(KnowledgeSource).count() == 0:
        sources = [
            (
                "ICAR Integrated Pest Management Principles",
                "ICAR / NIPHM",
                "https://niphm.gov.in/",
                "en",
                "IPM prioritizes monitoring, cultural practices, mechanical removal, and biological control (Trichogramma, Bt, NPV, neem) before any chemical intervention. Chemical sprays are only considered when Economic Threshold Levels (ETL) are exceeded and verified for the specific crop and pest.",
            ),
            (
                "CIB&RC Pesticide Registration & Safety Guidelines",
                "Central Insecticides Board & Registration Committee",
                "https://ppqs.gov.in/",
                "en",
                "Only CIB&RC-registered formulations with verified crop-pest label claims may be recommended. Always follow Pre-Harvest Interval (PHI), Re-Entry Interval (REI), and Personal Protective Equipment (PPE) instructions. Never apply unverified chemical mixtures.",
            ),
            (
                "Unknown & Beneficial Insect Protection Protocol",
                "ICAR-NBAIR",
                "https://www.nbair.res.in/",
                "en",
                "Unseen or uncertain insects may be beneficial predators (e.g., ladybird beetles, spiders, mirid bugs) or pollinators (honeybees). AgroShield AI blocks automatic chemical recommendations whenever an insect is classified as Unknown or Uncertain and routes the case to an agricultural expert.",
            ),
        ]
        for title, auth, url, lang, content in sources:
            db.add(KnowledgeSource(title=title, authority=auth, url=url, language=lang, content=content))

    db.commit()
