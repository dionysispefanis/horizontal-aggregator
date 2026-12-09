# Vocabulary used by the mock data generator.
# Every industry has its own skills, services and needs.

INDUSTRIES = {
    "agrifood": {
        "skills": [
            "organic farming", "olive oil production", "irrigation systems",
            "greenhouse management", "crop planning", "soil analysis",
            "food safety", "farm logistics", "beekeeping", "dairy processing",
            "wine making", "farm management software", "cold storage",
            "export logistics", "quality control", "agritech sensors",
            "pest management", "food labeling", "harvest planning",
            "farm to table sales",
        ],
        "services": [
            "olive oil", "organic vegetables", "honey", "cheese", "wine",
            "fresh fruit", "packaged snacks", "catering supplies",
            "farm tours", "agricultural consulting",
            "greenhouse installation", "food delivery",
        ],
        "needs": [
            "web design", "online store", "export partners",
            "packaging design", "digital marketing", "accounting",
            "drone mapping", "cold chain logistics",
        ],
    },

    "software": {
        "skills": [
            "python programming", "javascript", "react development",
            "backend development", "mobile app development",
            "database design", "cloud deployment", "devops",
            "api integration", "machine learning", "data engineering",
            "cybersecurity", "software testing", "system architecture",
            "agile delivery", "technical documentation",
            "saas product design", "web scraping", "chatbot development",
            "automation scripts",
        ],
        "services": [
            "custom software", "web application development", "mobile apps",
            "saas subscriptions", "it support", "cloud migration",
            "data analytics dashboards", "api development",
            "e-commerce platforms", "software maintenance", "ai prototypes",
            "cybersecurity audits", "online booking system", "payment integration", "crm software",
            "learning platform", "property listing platform",
            "inventory software", "data analytics", "web development",
            "online store",
        ],
        "needs": [
            "ux design", "branding", "digital marketing", "legal advice",
            "accounting", "business development", "copywriting",
            "investor introductions",
        ],
    },

    "tourism": {
        "skills": [
            "tour guiding", "hotel management", "event planning",
            "customer service", "itinerary design", "reservation management",
            "hospitality marketing", "restaurant management", "yacht charter",
            "cultural heritage knowledge", "foreign languages",
            "revenue management", "housekeeping operations",
            "concierge services", "ecotourism", "wine tasting",
            "outdoor activities", "airport transfers", "local cuisine",
            "travel booking systems",
        ],
        "services": [
            "guided tours", "boutique hotel rooms", "vacation rentals",
            "boat trips", "cooking classes", "airport transfers",
            "wedding venues", "hiking excursions", "wine tours",
            "car rentals", "spa packages", "event catering",
        ],
        "needs": [
            "web design", "online booking system", "photography",
            "social media management", "translation", "accounting",
            "video production", "digital marketing",
        ],
    },

    "retail & e-commerce": {
        "skills": [
            "inventory management", "online store management",
            "product sourcing", "visual merchandising", "pricing strategy",
            "order fulfillment", "customer retention", "marketplace selling",
            "returns handling", "supplier negotiation", "point of sale systems",
            "product cataloguing", "dropshipping", "store operations",
            "customer support", "seasonal campaigns", "wholesale trading",
            "last mile delivery", "product bundling", "loyalty programs",
        ],
        "services": [
            "online clothing store", "handmade gifts", "home decor",
            "electronics retail", "pet supplies", "organic grocery delivery",
            "cosmetics shop", "furniture showroom", "toy store",
            "subscription boxes", "second hand marketplace",
            "wholesale distribution", "furniture suppliers", "building materials suppliers",
            "raw material suppliers", "medical equipment suppliers",
        ],
        "needs": [
            "product photography", "web design", "digital marketing",
            "logistics partner", "packaging design", "accounting",
            "social media management", "payment integration",
        ],
    },

    "creative & design": {
        "skills": [
            "graphic design", "brand identity", "ux design", "ui prototyping",
            "web design", "packaging design", "illustration", "photography",
            "product photography", "video production", "motion graphics",
            "copywriting", "social media management", "content strategy",
            "3d modeling", "video editing", "art direction", "typography",
            "photo retouching", "storyboarding",
        ],
        "services": [
            "logo design", "brand identity packages", "website design",
            "product photography", "event photography", "promotional videos",
            "social media content", "packaging design", "copywriting",
            "illustration commissions", "ux audits",
            "translation and localization", "digital marketing", "branding", 
            "translation", "product design",
        ],
        "needs": [
            "accounting", "legal advice", "web development",
            "printing partner", "equipment rental", "client introductions",
            "business development", "studio space",
        ],
    },

    "consulting & finance": {
        "skills": [
            "accounting", "bookkeeping", "tax planning", "financial modeling",
            "business planning", "legal advice", "contract drafting",
            "intellectual property", "grant writing", "funding applications",
            "investor relations", "market research", "strategy consulting",
            "hr consulting", "project management", "risk assessment",
            "auditing", "payroll", "business development",
            "gdpr compliance", "export partners", "client introductions",
            "investor introductions",
        ],
        "services": [
            "accounting services", "tax filing", "business plan writing",
            "startup consulting", "grant application support",
            "legal contracts", "company registration", "financial forecasting",
            "investor pitch coaching", "market research reports",
            "hr and payroll outsourcing", "gdpr compliance audits",
        ],
        "needs": [
            "web design", "branding", "crm software", "digital marketing",
            "office space", "graphic design", "video production",
            "data analytics",
        ],
    },

    "manufacturing": {
        "skills": [
            "cnc machining", "3d printing", "welding", "injection molding",
            "quality assurance", "lean manufacturing", "production planning",
            "cad design", "assembly line management", "metal fabrication",
            "woodworking", "textile production", "electronics assembly",
            "rapid prototyping", "supply chain management",
            "equipment maintenance", "industrial automation",
            "packaging production", "warehouse management",
            "health and safety compliance",
        ],
        "services": [
            "custom metal parts", "furniture manufacturing",
            "3d printed prototypes", "printing and labeling",
            "packaging manufacturing", "garment production",
            "electronics assembly", "contract manufacturing",
            "logistics and freight", "cold chain transport",
            "equipment rental", "industrial maintenance",
            "logistics partner", "printing partner", "cold chain logistics",
        ],
        "needs": [
            "product design", "raw material suppliers", "export partners",
            "web design", "digital marketing", "accounting",
            "inventory software", "product photography",
        ],
    },

    "health & wellness": {
        "skills": [
            "physiotherapy", "nutrition counseling", "personal training",
            "yoga instruction", "mental health counseling", "massage therapy",
            "sports coaching", "first aid training", "dental care",
            "elderly care", "occupational therapy", "pilates instruction",
            "wellness program design", "patient scheduling",
            "herbal medicine", "sleep coaching", "rehabilitation exercises",
            "health education", "fitness assessment", "meditation guidance",
        ],
        "services": [
            "physiotherapy sessions", "nutrition plans", "personal training",
            "yoga classes", "online therapy", "massage packages",
            "corporate wellness programs", "first aid courses",
            "home care for seniors", "fitness studio membership",
            "wellness retreats", "health check-ups",
        ],
        "needs": [
            "web design", "online booking system", "social media management",
            "photography", "accounting", "digital marketing",
            "studio space", "medical equipment suppliers",
        ],
    },

    "education & training": {
        "skills": [
            "curriculum design", "language teaching", "online course creation",
            "corporate training", "tutoring", "coding bootcamp instruction",
            "exam preparation", "instructional design", "public speaking",
            "workshop facilitation", "career coaching", "early childhood education",
            "special education", "academic writing", "e-learning production",
            "student assessment", "mentoring", "adult education",
            "stem education", "learning analytics",
        ],
        "services": [
            "private tutoring", "language courses", "online courses",
            "corporate training programs", "coding workshops",
            "exam preparation classes", "career coaching sessions",
            "summer camps", "teacher training", "after school programs",
            "certification courses", "educational games",
        ],
        "needs": [
            "learning platform", "video production", "graphic design",
            "web design", "digital marketing", "accounting",
            "classroom space", "legal advice",
        ],
    },

    "construction & real estate": {
        "skills": [
            "architectural design", "interior design", "structural engineering",
            "project estimation", "site management", "electrical installation",
            "plumbing", "hvac installation", "renovation", "roofing",
            "property valuation", "real estate sales", "property management",
            "tenant relations", "building permits", "land surveying",
            "energy efficiency audits", "landscaping", "construction safety",
            "bim modeling",
        ],
        "services": [
            "home renovation", "new house construction", "interior design",
            "architectural plans", "property sales", "property rentals",
            "property management", "energy efficiency upgrades",
            "landscaping", "electrical installation", "building inspections",
            "real estate valuation", "office space", "studio space", "classroom space",
            "drone mapping",
        ],
        "needs": [
            "furniture suppliers", "photography", "web design",
            "legal advice", "accounting", "building materials suppliers",
            "property listing platform", "digital marketing",
        ],
    }
}


# Skills that appear in every industry. They blur the industry borders
# a little, like in real life, so clusters are not perfectly separated.
COMMON_SKILLS = [
    "communication", "teamwork", "english language", "problem solving",
    "time management", "negotiation", "customer relations",
    "microsoft office", "budgeting", "presentation skills",
]

# Countries, each with a few cities.
# "region" in the database is the country, the city goes to "attributes".
REGIONS = {
    "Greece": ["Athens", "Thessaloniki", "Heraklion", "Patras", "Volos"],
    "United Kingdom": ["London", "Manchester", "Edinburgh", "Bristol", "Birmingham"],
    "United States": ["San Francisco", "New York", "Austin", "Boston", "Seattle"],
    "Germany": ["Berlin", "Munich", "Hamburg", "Cologne"],
    "France": ["Paris", "Lyon", "Marseille", "Toulouse"],
    "Italy": ["Milan", "Rome", "Turin", "Bologna"],
    "Spain": ["Madrid", "Barcelona", "Valencia", "Seville"],
    "Netherlands": ["Amsterdam", "Rotterdam", "Utrecht", "Eindhoven"],
    "Cyprus": ["Nicosia", "Limassol", "Larnaca"],
}



# Company names are built as: <adjective> <noun> <industry word>,
# for example "Golden Falcon Farms".
NAME_ADJECTIVES = [
    "Nova", "Blue", "Green", "Golden", "Urban", "Bright", "Atlas", "Orbit",
    "Pure", "Nordic", "Summit", "Harbor", "Solar", "Vertex", "Craft", "Wild",
    "Prime", "Delta", "Echo", "Silver", "Crimson", "Swift", "Noble", "Lunar",
    "Amber", "Coastal", "Alpine", "Royal", "Fresh", "Iron",
]

NAME_NOUNS = [
    "Olive", "Falcon", "Anchor", "Compass", "Lantern", "Maple", "Cedar",
    "River", "Pine", "Pearl", "Fox", "Heron", "Oak", "Tide", "Spark",
    "Beacon", "Willow", "Cobalt", "Sage", "Thistle", "Meadow", "Ridge",
    "Bridge", "Arrow", "Canyon", "Lotus", "Ember", "Quill", "Orchid",
    "Pebble",
]

INDUSTRY_WORDS = {
    "agrifood": ["Farms", "Harvest", "Orchards", "Growers", "Agro", "Fields"],
    "software": ["Labs", "Systems", "Software", "Digital", "Tech", "Soft"],
    "tourism": ["Travel", "Escapes", "Tours", "Stays", "Voyages", "Hospitality"],
    "retail & e-commerce": ["Market", "Shop", "Store", "Goods", "Trading", "Outlet"],
    "creative & design": ["Studio", "Design", "Creative", "Works", "Collective", "Atelier"],
    "consulting & finance": ["Advisors", "Consulting", "Partners", "Capital", "Associates", "Group"],
    "manufacturing": ["Industries", "Manufacturing", "Works", "Fabrication", "Precision", "Engineering"],
    "health & wellness": ["Wellness", "Health", "Care", "Clinic", "Vitality", "Balance"],
    "education & training": ["Academy", "Learning", "Institute", "School", "Training", "Education"],
    "construction & real estate": ["Builders", "Properties", "Construction", "Estates", "Developments", "Homes"],
}

LEGAL_SUFFIXES = ["Ltd", "Co", "Group", "Inc", "SA", ""]