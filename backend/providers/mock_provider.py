import random
from providers.base import BaseAIProvider
from schemas.quiz import QuizResponse, Question

TOPIC_KNOWLEDGE_BASE = {
    "Water Conservation": [
        ("Which of the following is an effective way to conserve water at home?", "Conservation Methods", ["Fixing leaking pipes and faucets promptly", "Leaving taps running while brushing teeth", "Taking hour-long showers daily", "Watering the lawn during peak sunlight"], "Fixing leaking pipes and faucets promptly", "Repairing leaks prevents thousands of gallons of wasted water per household each year."),
        ("What percentage of the Earth's water is accessible liquid freshwater?", "Water Scarcity", ["Less than 1%", "About 10%", "Around 25%", "Nearly 50%"], "Less than 1%", "Although 71% of Earth is covered in water, only about 1% is accessible liquid freshwater."),
        ("Which household fixture typically accounts for the largest share of indoor water usage?", "Water Usage", ["Toilets", "Dishwashers", "Kitchen sinks", "Washing machines"], "Toilets", "Toilets account for roughly 25-30% of indoor household water use in standard homes."),
        ("How does rainwater harvesting benefit local environments?", "Conservation Methods", ["Reduces stormwater runoff and replenishes groundwater", "Increases soil erosion", "Accelerates evaporation rates", "Consumes municipal electricity"], "Reduces stormwater runoff and replenishes groundwater", "Collecting rainwater reduces urban flooding and eases demand on public water supplies."),
        ("What is 'virtual water' or embedded water?", "Water Scarcity", ["The hidden volume of water used to produce goods and food", "Water created in scientific laboratories", "Water used only in digital simulations", "Purified bottled drinking water"], "The hidden volume of water used to produce goods and food", "Virtual water refers to the water footprint involved in manufacturing items like clothing, food, and electronics."),
        ("Which agricultural technique drastically reduces water loss from evaporation?", "Agricultural Water", ["Drip irrigation", "Flood irrigation", "Unregulated overhead spraying", "Deep tilling"], "Drip irrigation", "Drip irrigation delivers water directly to plant roots, minimizing evaporative loss by up to 60%.")
    ],
    "Climate Change": [
        ("Which atmospheric gas is primarily responsible for recent human-caused greenhouse effect?", "Emissions & Warming", ["Carbon dioxide (CO₂)", "Helium (He)", "Oxygen (O₂)", "Argon (Ar)"], "Carbon dioxide (CO₂)", "Burning fossil fuels releases carbon dioxide, trapping heat in Earth's atmosphere."),
        ("What is the primary driver of rising sea levels worldwide?", "Oceanic Impacts", ["Thermal expansion of seawater and melting land ice", "Increased deep sea volcanic eruptions", "Heavy rainfall over oceans", "Sinking oceanic trenches"], "Thermal expansion of seawater and melting land ice", "Warming oceans expand in volume, while melting glaciers add water to ocean basins."),
        ("Which global agreement aims to limit warming well below 2°C above pre-industrial levels?", "Policy & Action", ["Paris Agreement", "Kyoto Protocol 1980", "Montreal Protocol", "Geneva Convention"], "Paris Agreement", "The Paris Agreement is a landmark international treaty on climate change adopted in 2015."),
        ("What natural ecosystem acts as an extremely high-capacity carbon sink?", "Nature Solutions", ["Mangroves and peatlands", "Paved parking lots", "Commercial landfills", "Desert sand dunes"], "Mangroves and peatlands", "Coastal mangroves and peat bogs store up to 5 times more carbon per hectare than terrestrial forests."),
        ("What is ocean acidification caused by?", "Oceanic Impacts", ["Absorption of excess atmospheric CO₂ by seawater", "Plastic litter in ocean gyres", "Oil spills from tankers", "Thermal pollution from coastal power plants"], "Absorption of excess atmospheric CO₂ by seawater", "Dissolved CO₂ forms carbonic acid, lowering seawater pH and harming shell-building marine life.")
    ],
    "Biodiversity": [
        ("What does the term 'biodiversity' refer to?", "Ecosystems", ["The variety of living organisms in an ecosystem or on Earth", "The total weight of rocks on a mountain", "The number of artificial parks in a city", "The volume of salt in sea water"], "The variety of living organisms in an ecosystem or on Earth", "Biodiversity encompasses species diversity, genetic variation, and ecosystem complexity."),
        ("Which of the following is considered a primary threat to global biodiversity?", "Threats & Loss", ["Habitat loss and deforestation", "Wildlife observation tours", "Scientific ecological studies", "Planting native trees"], "Habitat loss and deforestation", "Destroying natural habitats deprives species of shelter, food, and breeding grounds."),
        ("What role do pollinators like bees and butterflies play in ecosystems?", "Ecosystem Services", ["They fertilize plants, enabling fruit and seed production", "They purify ground water", "They regulate atmospheric pressure", "They prevent soil erosion directly"], "They fertilize plants, enabling fruit and seed production", "Pollinators are essential for reproducing over 75% of flowering plants and major crops."),
        ("What is an 'endangered species'?", "Threats & Loss", ["A species at high risk of extinction in the wild", "A species that lives in multiple countries", "A species newly created in a lab", "A non-native invasive plant"], "A species at high risk of extinction in the wild", "Endangered species face critical population declines due to threats like habitat loss and poaching."),
        ("How do nature reserves aid biodiversity?", "Conservation Methods", ["They safeguard habitats from destruction and human encroachment", "They reduce regional rainfall", "They increase chemical pesticide usage", "They clear forests for building roads"], "They safeguard habitats from destruction and human encroachment", "Protected areas maintain safe environments where flora and fauna can thrive.")
    ]
}

KIDS_TOPIC_KNOWLEDGE_BASE = {
    "Water Conservation": [
        ("What is a super easy way to save water at home every morning?", "Daily Habits", ["Turn off the tap while brushing your teeth", "Leave the faucet running full blast", "Water plastic toy plants with fresh water", "Fill the bathtub all the way to the top"], "Turn off the tap while brushing your teeth", "Turning off the tap while brushing your teeth can save up to 8 gallons of clean water every day!"),
        ("What should you do if you notice a sink faucet dripping water drop by drop?", "Saving Water", ["Tell a parent or adult so it can be fixed", "Ignore it and walk away", "Put paper over it to hide the water", "Turn it on more to make it drip faster"], "Tell a parent or adult so it can be fixed", "Even a small drip can waste hundreds of glasses of water over time!"),
        ("Which of these activities uses the least amount of water?", "Clean Habits", ["Taking a quick 5-minute shower", "Taking an hour-long bubble bath", "Leaving the hose running on the driveway", "Running the dishwasher for just one spoon"], "Taking a quick 5-minute shower", "Quick showers use much less water than filling a whole bathtub."),
        ("How can you help outdoor plants without wasting drinking water?", "Nature & Plants", ["Use leftover water from washing veggies or a rainwater bucket", "Spray clean drinking water on the sidewalk", "Pour soapy bubble water on flower petals", "Dig up all the flowers"], "Use leftover water from washing veggies or a rainwater bucket", "Plants love rainwater and clean leftover water from rinsing fruits and vegetables!"),
        ("Why is clean water so important for all living things?", "Living World", ["All people, animals, and plants need it to stay healthy and alive", "It is only used for swimming pools", "Only fish need water to survive", "Water is only used for washing cars"], "All people, animals, and plants need it to stay healthy and alive", "Clean fresh water is essential for every living creature on Earth to grow and thrive.")
    ],
    "Climate Change": [
        ("What do green trees and plants breathe in that helps keep our air clean?", "Plants & Air", ["Carbon dioxide", "Plastic dust", "Steam", "Smoke"], "Carbon dioxide", "Trees absorb carbon dioxide from the air and give us fresh, clean oxygen to breathe!"),
        ("Which of these is a clean way to travel to school or the park that doesn't cause air smoke?", "Clean Travel", ["Riding a bicycle or walking", "Riding in a giant gas-guzzling truck alone", "Flying in a private jet", "Riding a diesel tractor"], "Riding a bicycle or walking", "Walking and riding bikes keep us fit and produce zero smoke or pollution."),
        ("What gives us warm, clean energy from high up in the sky?", "Sun Power", ["The Sun (Solar energy)", "A flashlight", "A candle", "A microwave"], "The Sun (Solar energy)", "The Sun shines every day and can make clean electricity using solar panels!")
    ],
    "Biodiversity": [
        ("Why are buzzing bees so important in gardens and farms?", "Busy Helpers", ["They help flowers make seeds and fruits by spreading pollen", "They eat all the flowers so they disappear", "They build stone houses for birds", "They scare away friendly earthworms"], "They help flowers make seeds and fruits by spreading pollen", "Bees pollinate flowers, which lets plants grow delicious fruits like apples, berries, and tomatoes!"),
        ("What is a natural home where birds, squirrels, and monkeys live together called?", "Animal Homes", ["A habitat (like a forest)", "A shopping mall", "A parking garage", "An airport"], "A habitat (like a forest)", "A habitat is a natural place where animals find food, water, and safe shelter."),
        ("What can we do to help birds in our backyard or balcony?", "Helping Wildlife", ["Put out a small bowl of clean water and seeds", "Throw plastic wrappers at their nests", "Cut down all flowering trees", "Make loud noises near their nests"], "Put out a small bowl of clean water and seeds", "Bird feeders and fresh water baths help local birds find food and stay hydrated!")
    ]
}

KIDS_GENERIC_TEMPLATES = [
    {
        "q": "When thinking about {topic}, what is the best eco-friendly action you can do at home?",
        "subtopic": "Simple Action",
        "options": [
            "Turn off lights and appliances when you leave the room",
            "Leave all televisions and lights turned on all night",
            "Throw plastic bottles out of the car window",
            "Use 10 paper towels to dry one hand"
        ],
        "correct": "Turn off lights and appliances when you leave the room",
        "exp": "Turning off lights when you leave a room saves electricity and helps protect our planet!"
    },
    {
        "q": "What should you do with an empty plastic bottle when you finish drinking?",
        "subtopic": "Recycling Fun",
        "options": [
            "Put it into the recycling bin so it can be made into new things",
            "Throw it on the playground grass",
            "Bury it in the sand at the beach",
            "Drop it into a river or pond"
        ],
        "correct": "Put it into the recycling bin so it can be made into new things",
        "exp": "Recycling plastic keeps trash out of nature and ocean waters!"
    }
]

GENERIC_QUESTION_TEMPLATES = [
    {
        "q": "When analyzing {topic} from a {difficulty} perspective, which strategy delivers the highest long-term environmental benefit?",
        "subtopic": "Strategic Solutions",
        "options": [
            "Implementing sustainable resource management and waste reduction",
            "Maximizing short-term resource extraction without oversight",
            "Relying solely on non-renewable energy inputs",
            "Delaying environmental conservation measures indefinitely"
        ],
        "correct": "Implementing sustainable resource management and waste reduction",
        "exp": "Sustainable resource management balances ecological health with human needs to ensure long-term stability."
    },
    {
        "q": "In the context of {topic} ({learning_goal}), what is a key indicator of ecological sustainability?",
        "subtopic": "Ecological Health",
        "options": [
            "Reduced carbon footprint and preservation of natural habitat integrity",
            "Unrestricted industrial pollutant discharge into waterways",
            "High consumption of single-use non-biodegradable plastics",
            "Depletion of subterranean aquifers beyond recharge rates"
        ],
        "correct": "Reduced carbon footprint and preservation of natural habitat integrity",
        "exp": "Maintaining habitat integrity and lowering emissions are fundamental pillars of ecological sustainability."
    }
]

class MockProvider(BaseAIProvider):
    def generate_quiz(self, topic: str, difficulty: str = "beginner", question_count: int = 5, learning_goal: str = "General Awareness", target_audience: str = "teens") -> QuizResponse:
        questions = []
        is_kids = (target_audience or "").lower().strip() == "kids"

        normalized_topic = (topic or "").strip().lower()
        if is_kids:
            kb_map = {k.lower(): v for k, v in KIDS_TOPIC_KNOWLEDGE_BASE.items()}
            kb_items = kb_map.get(normalized_topic, [])
            template_pool = list(KIDS_GENERIC_TEMPLATES)
        else:
            kb_map = {k.lower(): v for k, v in TOPIC_KNOWLEDGE_BASE.items()}
            kb_items = kb_map.get(normalized_topic, [])
            template_pool = list(GENERIC_QUESTION_TEMPLATES)

        idx = 1
        # Use known KB items if available
        for item in kb_items:
            if idx > question_count:
                break
            q_text, st, options, correct, exp = item
            # Shuffle options deterministically or randomly so correct answer position varies!
            shuffled_opts = list(options)
            random.shuffle(shuffled_opts)
            questions.append(Question(
                id=idx,
                question=q_text,
                subtopic=st,
                options=shuffled_opts,
                correctAnswer=correct,
                explanation=exp
            ))
            idx += 1

        # Fill remaining with dynamic custom templates matching topic, difficulty, learning_goal
        random.shuffle(template_pool)

        while idx <= question_count:
            tmpl = template_pool[(idx - 1) % len(template_pool)]
            q_text = tmpl["q"].format(topic=topic, difficulty=difficulty, learning_goal=learning_goal)
            options = list(tmpl["options"])
            random.shuffle(options)
            questions.append(Question(
                id=idx,
                question=q_text,
                subtopic=tmpl["subtopic"],
                options=options,
                correctAnswer=tmpl["correct"],
                explanation=tmpl["exp"]
            ))
            idx += 1

        return QuizResponse(
            topic=topic,
            difficulty=difficulty,
            target_audience=target_audience,
            questions=questions[:question_count]
        )
