from apps.marketplace.models import Vertical, Category

# Create Verticals (main groups)
verticals_data = {
    "Home & Property Services": {"icon": "fa-home", "order": 1},
    "Freelancers & Professional Services": {"icon": "fa-briefcase", "order": 2},
    "Event Services": {"icon": "fa-calendar", "order": 3},
    "Auto & Mechanical": {"icon": "fa-car", "order": 4},
    "Other Services": {"icon": "fa-ellipsis-h", "order": 5},
}

verticals = {}
for name, data in verticals_data.items():
    vertical, _ = Vertical.objects.get_or_create(
        name=name,
        defaults={
            'slug': name.lower().replace(' & ', '-').replace(' ', '-'),
            'icon': data['icon'],
            'order': data['order']
        }
    )
    verticals[name] = vertical
    print(f"✓ Created vertical: {name}")

# Create categories for Home & Property Services
home = verticals["Home & Property Services"]
categories_home = {
    "Plumbing": "Leaks, pipe installation, bathroom fitting, water tanks",
    "Electrical": "House wiring, fault finding, solar installation, generators",
    "Building & Construction": "Bricklaying, roofing, plastering, tiling, general building",
    "Carpentry & Joinery": "Furniture making, door/window fitting, shelving, repairs",
    "Welding & Metalwork": "Gate manufacturing, metal repairs, steel structures, burglar bars",
    "Painting & Decorating": "Interior/exterior painting, wallpaper, finishes",
    "Cleaning Services": "House cleaning, office cleaning, post-construction cleanup, laundry work",
    "Pest Control": "Termites, rodents, cockroaches, fumigation",
    "Gardening & Landscaping": "Lawn mowing, tree trimming, garden design, irrigation, ploughing, planting",
    "Smart Home Installation": "Security cameras, smart locks, automation setup",
}

for name, desc in categories_home.items():
    cat, _ = Category.objects.get_or_create(
        vertical=home,
        name=name,
        defaults={'description': desc, 'slug': name.lower().replace(' & ', '-').replace(' ', '-')}
    )
    print(f"  ✓ {name}")

# Create categories for Freelancers
freelance = verticals["Freelancers & Professional Services"]
categories_freelance = {
    "Graphic Design & Video Editing": "Logos, branding, flyers, social media graphics, posters",
    "Web & App Development": "Websites, mobile apps, e-commerce, system development",
    "Writing & Translation": "CV writing, content writing, translation, copywriting",
    "Digital Marketing": "Social media management, SEO, Facebook/Google ads, blogger",
    "IT Support & Phone Repairs": "Computer repairs, phone repairs, computer networking, software installation, cybersecurity",
    "Virtual Assistance": "Data entry, email management, scheduling, admin tasks",
    "Legal Services": "Legal representative, contract review, document drafting, trademark registration",
    "Studio Sessions": "Commercial voice overs, podcast editing, audiobook recording",
}

for name, desc in categories_freelance.items():
    cat, _ = Category.objects.get_or_create(
        vertical=freelance,
        name=name,
        defaults={'description': desc, 'slug': name.lower().replace(' & ', '-').replace(' ', '-')}
    )
    print(f"  ✓ {name}")

# Create categories for Event Services
event = verticals["Event Services"]
categories_event = {
    "DJ & Sound": "Weddings, parties, events, sound system setup",
    "MC & Hosting": "Event hosting, announcements, crowd management",
    "Catering": "Food preparation, event meals, braai services, cake & dessert",
    "Event Decor": "Decor setup, draping, flower arrangements, themed decor, house decor",
    "Tent & Furniture Hire": "Tents, chairs, tables, staging, linen",
    "Makeup & Hair": "Bridal makeup, event hairstyling, grooming",
    "Wedding & Event Planning": "Full wedding coordination, vendor management, timelines, full event planning",
    "Photography & Videography": "Events, portraits, product photography, real estate, weddings, corporate video, editing, drone footage",
    "Security": "Security guards for establishments, event security, crowd control, bouncers, bag checking, VIP protection",
}

for name, desc in categories_event.items():
    cat, _ = Category.objects.get_or_create(
        vertical=event,
        name=name,
        defaults={'description': desc, 'slug': name.lower().replace(' & ', '-').replace(' ', '-')}
    )
    print(f"  ✓ {name}")

# Create categories for Auto & Mechanical
auto = verticals["Auto & Mechanical"]
categories_auto = {
    "Vehicle Repairs & Auto Electrical": "Key cutting & locksmith, sound system fitting, engine repairs, car pimping, diagnostics, servicing, gearbox, car wiring, lights, alternators, starter motors",
    "Panel Beating & Spray Painting": "Dent repair, spray painting, bodywork, accident repairs",
}

for name, desc in categories_auto.items():
    cat, _ = Category.objects.get_or_create(
        vertical=auto,
        name=name,
        defaults={'description': desc, 'slug': name.lower().replace(' & ', '-').replace(' ', '-')}
    )
    print(f"  ✓ {name}")

# Create categories for Other Services
other = verticals["Other Services"]
categories_other = {
    "Tutoring": "Supplemental classes, maths, English, science, exam prep, computer lessons",
    "Fitness Training": "Personal training, gym instruction, group classes",
    "Appliance Repair": "Fridges, washing machines, stoves, microwaves",
    "Transport & Logistics": "Logistics, cabs, house relocations, towing services, emergency towing, roadside assistance, vehicle transport",
}

for name, desc in categories_other.items():
    cat, _ = Category.objects.get_or_create(
        vertical=other,
        name=name,
        defaults={'description': desc, 'slug': name.lower().replace(' & ', '-').replace(' ', '-')}
    )
    print(f"  ✓ {name}")

print("\n✅ ALL DONE! Your categories are now in the database.")
