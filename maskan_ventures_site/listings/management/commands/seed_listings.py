from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.utils.text import slugify
from listings.models import Property, Testimonial, PartnerLogo, Agent, Lead, Article

PROPERTIES = [
    {
        "title": "Prime Riverside Plot – Ruiru",
        "property_type": "residential",
        "county": "Kiambu",
        "location": "Ruiru, off Kiambu Road",
        "description": (
            "A serene half-acre riverside plot minutes from Ruiru town, ideal for a private "
            "residence or weekend retreat. Ready title deed, all-weather road access, and "
            "electricity within 100m. Neighboring developments already underway."
        ),
        "price": 4500000,
        "size_acres": 0.5,
        "image_url": "https://picsum.photos/seed/ruiru-riverside/900/650",
        "latitude": -1.1499, "longitude": 36.9580,
        "is_featured": True, "is_top_pick": True,
    },
    {
        "title": "Highland Farm – Nyahururu",
        "property_type": "farm",
        "county": "Laikipia",
        "location": "Nyahururu, near Ol Kalou road",
        "description": (
            "5 productive acres of red volcanic soil, perfect for dairy farming or horticulture. "
            "Borehole on site, fenced perimeter, and 20 minutes from Nyahururu town center."
        ),
        "price": 6800000,
        "size_acres": 5,
        "image_url": "https://picsum.photos/seed/nyahururu-farm/900/650",
        "latitude": 0.0362, "longitude": 36.3628,
        "is_featured": True,
    },
    {
        "title": "Coastal View Land – Kilifi",
        "property_type": "recreational",
        "county": "Kilifi",
        "location": "Vipingo Ridge, Kilifi",
        "description": (
            "One acre with distant ocean views, 5km from Vipingo beach. Gated community with "
            "24-hour security, ideal for a holiday home or Airbnb investment."
        ),
        "price": 9200000,
        "size_acres": 1,
        "image_url": "https://picsum.photos/seed/kilifi-coast/900/650",
        "latitude": -3.7180, "longitude": 39.8235,
        "is_featured": True,
    },
    {
        "title": "Maasai Mara Gateway Ranch",
        "property_type": "ranch",
        "county": "Kajiado",
        "location": "Ngong-Kiserian corridor",
        "description": (
            "Expansive 20-acre ranch bordering community conservancy land. Suited for eco-tourism "
            "development, cattle ranching, or long-term land banking. Clean title, no encumbrances."
        ),
        "price": 15000000,
        "size_acres": 20,
        "image_url": "https://picsum.photos/seed/kajiado-ranch/900/650",
        "latitude": -1.5245, "longitude": 36.7820,
        "is_featured": True,
    },
    {
        "title": "Lakeside Residential Plot – Naivasha",
        "property_type": "residential",
        "county": "Nakuru",
        "location": "Naivasha, near Lake Oloiden",
        "description": (
            "Quarter-acre residential plot in a gated scheme with lake views, tarmac access, and "
            "piped water connection already installed. Walking distance to Naivasha town."
        ),
        "price": 3200000,
        "size_acres": 0.25,
        "image_url": "https://picsum.photos/seed/naivasha-lake/900/650",
        "latitude": -0.7167, "longitude": 36.4356,
        "is_featured": True,
    },
    {
        "title": "Machakos Hilltop Retreat",
        "property_type": "recreational",
        "county": "Machakos",
        "location": "Machakos town, Kangundo Road",
        "description": (
            "2-acre hilltop parcel with panoramic views over Machakos town, cool climate, and "
            "murram road access. Popular area for weekend homes and small-scale farming."
        ),
        "price": 5100000,
        "size_acres": 2,
        "image_url": "https://picsum.photos/seed/machakos-hilltop/900/650",
        "latitude": -1.5177, "longitude": 37.2634,
        "is_featured": True,
    },
    {
        "title": "Commercial Frontage – Eldoret Bypass",
        "property_type": "commercial",
        "county": "Uasin Gishu",
        "location": "Eldoret Bypass, near Sosiani River",
        "description": (
            "Half-acre commercial plot fronting the busy Eldoret bypass, zoned for mixed-use "
            "development. High visibility, ideal for retail, fuel station, or warehousing."
        ),
        "price": 11000000,
        "size_acres": 0.5,
        "image_url": "https://picsum.photos/seed/eldoret-commercial/900/650",
        "latitude": 0.5143, "longitude": 35.2698,
    },
    {
        "title": "Nyeri Tea-Belt Smallholding",
        "property_type": "farm",
        "county": "Nyeri",
        "location": "Karatina, Nyeri County",
        "description": (
            "3 acres in Nyeri's fertile tea-growing belt with existing tea bushes and a small "
            "avocado orchard. Reliable rainfall, all-weather access road, near Karatina market."
        ),
        "price": 4200000,
        "size_acres": 3,
        "image_url": "https://picsum.photos/seed/nyeri-tea/900/650",
        "latitude": -0.4816, "longitude": 37.1329,
    },
]

TESTIMONIALS = [
    {
        "name": "Grace Wanjiru",
        "role": "Land Buyer, Kiambu County",
        "quote": "Maskan Ventures made the entire process transparent — no hidden commissions, "
                  "and the title was verified before I paid a single shilling.",
        "avatar_url": "https://i.pravatar.cc/150?img=32",
        "rating": 5,
    },
    {
        "name": "David Otieno",
        "role": "Investor, Nairobi",
        "quote": "I bought two plots through their platform. The site visit coordination and "
                  "survey verification saved me from what would've been a bad deal elsewhere.",
        "avatar_url": "https://i.pravatar.cc/150?img=12",
        "rating": 5,
    },
    {
        "name": "Amina Hassan",
        "role": "First-time Buyer, Kilifi County",
        "quote": "As a diaspora buyer, I was nervous about fraud. Their verified listings and "
                  "video walkthroughs gave me the confidence to buy remotely.",
        "avatar_url": "https://i.pravatar.cc/150?img=45",
        "rating": 5,
    },
    {
        "name": "Peter Kamau",
        "role": "Farmer, Nyeri County",
        "quote": "Sold my late father's land through Maskan Ventures in under six weeks, at a "
                  "fair price and with none of the usual broker headaches.",
        "avatar_url": "https://i.pravatar.cc/150?img=51",
        "rating": 4,
    },
]

PARTNERS = [
    {"name": "Land Institute of Kenya", "logo_url": "https://placehold.co/160x60?text=LIK"},
    {"name": "Ardhisasa", "logo_url": "https://placehold.co/160x60?text=Ardhisasa"},
    {"name": "Kenya Bankers Association", "logo_url": "https://placehold.co/160x60?text=KBA"},
    {"name": "National Land Commission", "logo_url": "https://placehold.co/160x60?text=NLC"},
]

AGENTS = [
    {"username": "jane.mwangi", "first_name": "Jane", "last_name": "Mwangi", "phone": "+254 711 222 333"},
    {"username": "brian.otieno", "first_name": "Brian", "last_name": "Otieno", "phone": "+254 722 333 444"},
]

ARTICLES = [
    {
        "title": "How to Check Zoning Laws Before Buying Land in Kenya",
        "category": "zoning",
        "excerpt": "Zoning determines what you can legally build or farm on a parcel. Here's how to verify it before you commit.",
        "content": (
            "Zoning laws dictate how a piece of land can be used — residential, agricultural, commercial, "
            "or mixed-use — and building on the wrong zone can lead to demolition orders, fines, or a plot "
            "you simply can't develop the way you planned.\n\n"
            "Start with the county government's physical planning department. Every county in Kenya maintains "
            "zoning and land use plans, and most now allow you to search parcel numbers through the Ardhisasa "
            "platform or your county's e-citizen portal. Request a Certificate of Search and a copy of the "
            "current zoning designation for the specific parcel, not just the general area — zoning can change "
            "block by block, especially near urban boundaries.\n\n"
            "If you're buying agricultural land with plans to eventually subdivide or convert it, check whether "
            "the area falls under an approved Local Physical Development Plan. Conversion from agricultural to "
            "residential or commercial use typically requires county approval and can take months, so factor "
            "that timeline into your purchase decision.\n\n"
            "Finally, visit the local Ward Administrator or county planning office in person if possible. "
            "Online records are improving but aren't always current, and a short conversation with a local "
            "planning officer can surface restrictions — like proximity to protected wetlands, riparian "
            "reserves, or road reserves — that don't always show up in a basic search."
        ),
        "featured_image_url": "https://picsum.photos/seed/zoning-guide/900/500",
        "is_published": True,
    },
    {
        "title": "Perc Test Basics: What Every Land Buyer Should Know",
        "category": "due_diligence",
        "excerpt": "If your land doesn't have sewer access, a percolation (perc) test tells you whether a septic system will actually work.",
        "content": (
            "A percolation test — usually just called a 'perc test' — measures how quickly water drains through "
            "the soil on a piece of land. It matters most when a property isn't connected to a municipal sewer "
            "line and you'll need a septic system, which is common on rural and agricultural parcels across Kenya.\n\n"
            "The test itself is straightforward: a technician digs one or more holes to a set depth, fills them "
            "with water, and times how long it takes to drain. Soil that drains too slowly (heavy clay) can cause "
            "septic systems to back up and fail; soil that drains too fast (loose sand near a water table) risks "
            "contaminating groundwater. Both outcomes can mean the standard septic design won't be approved, or "
            "that you'll need a more expensive engineered system.\n\n"
            "Order the perc test before you finalize a purchase, not after. It typically costs a small fraction "
            "of the land price but can save you from buying a parcel that's effectively unbuildable without a "
            "costly workaround. Ask the testing company for a written report referencing the specific parcel "
            "number, and keep it with your other due diligence documents.\n\n"
            "If a parcel has already got an existing septic system, ask for its installation records and last "
            "inspection date rather than assuming it's compliant — older systems installed before current "
            "county regulations may need to be upgraded before you can build additional structures."
        ),
        "featured_image_url": "https://picsum.photos/seed/perc-test-guide/900/500",
        "is_published": True,
    },
    {
        "title": "How to Buy Land in Kenya: A Step-by-Step Guide",
        "category": "buying_guide",
        "excerpt": "From shortlisting a parcel to registering the transfer — the full process, in order.",
        "content": (
            "Buying land is one of the largest purchases most people make, and in Kenya the process has enough "
            "moving parts that skipping a step can cost you the entire investment. Here's the order that "
            "protects you best.\n\n"
            "1. Shortlist and visit. Never buy land you haven't physically visited. Confirm the boundaries "
            "match what's advertised, check accessibility by road, and talk to neighboring landowners about "
            "the seller's history with the parcel.\n\n"
            "2. Verify the title. Conduct an official search at the relevant Land Registry (or via Ardhisasa) "
            "to confirm the seller is the registered owner, the land is free of caveats, cautions, or charges, "
            "and the parcel number matches the title deed exactly.\n\n"
            "3. Confirm survey and beacons. Engage a licensed surveyor to reconfirm boundaries on the ground "
            "match the registered survey plan. Disputed or shifted beacons are one of the most common sources "
            "of land conflict.\n\n"
            "4. Do full due diligence. Check zoning, any easements or way-leaves (for roads, power lines, or "
            "pipelines crossing the land), water rights, and — for larger or resource-rich parcels — mineral "
            "rights. Use a due diligence checklist so nothing gets missed.\n\n"
            "5. Draft and sign the sale agreement. Have a qualified advocate draft the agreement, including "
            "the agreed price, payment schedule, and conditions for transfer. Both parties should sign in the "
            "presence of witnesses.\n\n"
            "6. Pay stamp duty and apply for transfer. Stamp duty is calculated on the land's value and must "
            "be paid before the transfer can be registered. Your advocate typically handles the Lands Office "
            "submission.\n\n"
            "7. Register the transfer. Once approved, the new title deed is issued in your name. Keep certified "
            "copies of every document — the title, sale agreement, search certificate, and payment receipts."
        ),
        "featured_image_url": "https://picsum.photos/seed/buying-guide/900/500",
        "is_published": True,
    },
    {
        "title": "The Ultimate Land Due Diligence Checklist: Mineral Rights, Water Rights & Easements Explained",
        "category": "due_diligence",
        "excerpt": "The technical checks that separate a safe land purchase from an expensive mistake — explained in plain language.",
        "content": (
            "Most land disputes trace back to a handful of checks that buyers skipped or didn't know to ask "
            "about. Here's what each one means and why it matters.\n\n"
            "Mineral rights determine who owns what's beneath the surface — sand, stone, minerals, or other "
            "extractable resources. In many jurisdictions these can be separated from surface ownership and "
            "held by a different party or the state. If mineral rights aren't included in your purchase, someone "
            "else could have a legal claim to extract from your land later.\n\n"
            "Water rights cover access to and use of any water source on or bordering the parcel — a river, "
            "borehole, spring, or dam. Confirm whether an existing borehole has a valid permit from the Water "
            "Resources Authority, and whether any water access is shared with neighboring parcels.\n\n"
            "Easements and way-leaves are legal rights that let a third party use part of your land for a "
            "specific purpose — a shared access road, a power line corridor, or a pipeline. These are usually "
            "noted on the title deed or survey plan, but not always. Ask directly and inspect the land for "
            "physical evidence like pylons, pipe markers, or well-worn access paths.\n\n"
            "Title verification confirms the seller actually owns the land free of disputes. Order an official "
            "search and check for any caveats, cautions, or outstanding charges (such as a bank loan secured "
            "against the land).\n\n"
            "Beyond these four, a complete checklist should also cover: zoning and land use restrictions, "
            "access to a public road, boundary and beacon confirmation by a licensed surveyor, environmental "
            "considerations (proximity to riparian reserves or protected areas), and outstanding land rates or "
            "levies owed to the county.\n\n"
            "Download our free due diligence checklist PDF below to work through every item systematically "
            "before you make an offer."
        ),
        "featured_image_url": "https://picsum.photos/seed/due-diligence-guide/900/500",
        "is_published": True,
    },
]

SAMPLE_LEADS = [
    {"name": "Samuel Kiptoo", "email": "samuel.k@example.com", "phone": "+254 733 111 222",
     "message": "Interested in the Ruiru riverside plot, is the title deed ready for transfer?",
     "source": "property_detail", "status": "new"},
    {"name": "Faith Njeri", "email": "faith.njeri@example.com", "phone": "+254 744 222 333",
     "message": "I have 4 acres in Nyeri I'd like to sell, can someone call me?",
     "source": "sell_form", "status": "contacted"},
    {"name": "Mohamed Ali", "email": "mohamed.ali@example.com", "phone": "+254 755 333 444",
     "message": "Looking for commercial land near Eldoret for a warehouse.",
     "source": "homepage_cta", "status": "qualified"},
]


class Command(BaseCommand):
    help = "Seed the database with placeholder Maskan Ventures listings, agents, testimonials, leads, and partners."

    def handle(self, *args, **options):
        User = get_user_model()

        Lead.objects.all().delete()
        Property.objects.all().delete()
        Testimonial.objects.all().delete()
        PartnerLogo.objects.all().delete()

        # Superuser for /admin/ and /admin-panel/ access
        if not User.objects.filter(username="admin").exists():
            User.objects.create_superuser("admin", "admin@maskanventures.co.ke", "MaskanAdmin2026!")
            self.stdout.write(self.style.SUCCESS("Created superuser 'admin' / password 'MaskanAdmin2026!' — change this immediately."))

        agents = []
        for data in AGENTS:
            user, created = User.objects.get_or_create(
                username=data["username"],
                defaults={"first_name": data["first_name"], "last_name": data["last_name"], "is_staff": True},
            )
            if created:
                user.set_password("MaskanAgent2026!")
                user.save()
            agent, _ = Agent.objects.get_or_create(user=user, defaults={"phone": data["phone"]})
            agents.append(agent)

        properties = []
        for i, data in enumerate(PROPERTIES):
            slug = slugify(data["title"])
            prop = Property.objects.create(slug=slug, display_order=i, listing_agent=agents[i % len(agents)], **data)
            properties.append(prop)

        for data in TESTIMONIALS:
            Testimonial.objects.create(**data)

        for data in PARTNERS:
            PartnerLogo.objects.create(**data)

        for i, data in enumerate(SAMPLE_LEADS):
            Lead.objects.create(
                property=properties[i % len(properties)],
                assigned_agent=agents[i % len(agents)] if data["status"] != "new" else None,
                **data,
            )

        Article.objects.all().delete()
        for data in ARTICLES:
            slug = slugify(data["title"])
            Article.objects.create(
                slug=slug,
                author=agents[0] if agents else None,
                published_at=timezone.now(),
                **data,
            )

        self.stdout.write(self.style.SUCCESS(
            f"Seeded {len(PROPERTIES)} properties, {len(agents)} agents, {len(TESTIMONIALS)} testimonials, "
            f"{len(SAMPLE_LEADS)} sample leads, {len(ARTICLES)} resource guides, {len(PARTNERS)} partner logos."
        ))
