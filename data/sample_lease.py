"""Sample lease document data for testing."""

SAMPLE_LEASE_SECTIONS = [
    {
        "section": "1.0 General Terms",
        "content": """This lease agreement is entered into between the Landlord and the Tenant for the rental of residential property. The lease term is for a minimum of 12 months unless otherwise specified. Both parties agree to abide by all terms and conditions outlined in this document."""
    },
    {
        "section": "2.0 Rent Payment",
        "content": """Monthly rent is due on the 1st day of each month. Payment must be made via debit order or electronic transfer. A grace period of 5 days is allowed, after which a late fee of R250 will be applied. Rent increases are limited to 8% annually and require 60 days written notice."""
    },
    {
        "section": "3.0 Security Deposit",
        "content": """A security deposit equal to one month's rent is required before move-in. This deposit will be held in a separate interest-bearing account. The deposit will be refunded within 14 days of lease termination, minus any deductions for damages beyond normal wear and tear."""
    },
    {
        "section": "4.0 Pet Policy",
        "content": """Pets are allowed with prior written approval from the Landlord. A maximum of 2 pets per unit is permitted. Pets must not exceed 25 pounds in weight. A non-refundable pet deposit of R1,500 per pet is required. All pets must be registered with management and have current vaccinations. Tenants are responsible for any damage caused by pets."""
    },
    {
        "section": "4.1 Pet Restrictions",
        "content": """The following breeds are not permitted: Pit Bulls, Rottweilers, Dobermans, and any aggressive breeds as determined by management. Exotic pets including reptiles, birds, and rodents require special approval. Service animals and emotional support animals are exempt from breed restrictions but must be properly documented."""
    },
    {
        "section": "5.0 Noise Policy",
        "content": """Quiet hours are enforced between 10:00 PM and 7:00 AM on weekdays, and 11:00 PM and 8:00 AM on weekends. Excessive noise that disturbs other tenants is prohibited at all times. This includes loud music, parties, construction work, and other disruptive activities. First violation results in a warning, subsequent violations may result in fines or lease termination."""
    },
    {
        "section": "6.0 Maintenance Requests",
        "content": """Tenants must report all maintenance issues within 48 hours of discovery. Emergency maintenance (water leaks, electrical issues, security concerns) should be reported immediately via the emergency hotline. Non-emergency requests can be submitted through the tenant portal or email. Response times: Emergency (24 hours), Urgent (72 hours), Routine (7 days)."""
    },
    {
        "section": "6.1 Tenant Responsibilities",
        "content": """Tenants are responsible for minor maintenance including changing light bulbs, replacing air filters monthly, keeping drains clear, and maintaining cleanliness. Damage caused by tenant negligence will be charged to the tenant. Regular property inspections may be conducted with 24 hours notice."""
    },
    {
        "section": "7.0 Alterations and Modifications",
        "content": """No structural alterations or modifications may be made without written consent from the Landlord. Painting walls requires approval and must use neutral colors. All modifications must be restored to original condition upon move-out unless otherwise agreed. Unauthorized alterations may result in charges and/or lease termination."""
    },
    {
        "section": "8.0 Parking",
        "content": """Each unit is allocated one covered parking space. Additional parking spaces may be rented for R300 per month subject to availability. Visitor parking is available on a first-come, first-served basis for a maximum of 48 hours. Vehicles must display valid parking permits. Unauthorized vehicles will be towed at owner's expense."""
    },
    {
        "section": "9.0 Utilities",
        "content": """Water and sewage are included in the monthly rent. Electricity is billed separately based on individual meter readings. Tenants are responsible for setting up and paying for internet, cable, and telephone services. Utility bills must be kept current to avoid service interruption."""
    },
    {
        "section": "10.0 Lease Termination",
        "content": """Either party may terminate the lease with 60 days written notice. Early termination by tenant requires payment of 2 months rent as penalty unless a suitable replacement tenant is found. The property must be returned in clean condition with all keys and access devices. Final inspection will be scheduled within 7 days of move-out."""
    },
    {
        "section": "11.0 Guest Policy",
        "content": """Guests may stay for a maximum of 14 consecutive days. Guests staying longer than 14 days must be registered with management and may require additional fees. Tenants are responsible for their guests' behavior and any damages caused. Unauthorized long-term guests may be considered lease violations."""
    },
    {
        "section": "12.0 Smoking Policy",
        "content": """Smoking is strictly prohibited inside all units and common areas. Designated smoking areas are provided outside the building at least 25 feet from entrances. Violation of the smoking policy will result in a R500 fine and professional cleaning charges. Repeated violations may result in lease termination."""
    },
    {
        "section": "13.0 Insurance",
        "content": """Tenants are strongly encouraged to obtain renter's insurance to cover personal belongings and liability. The Landlord's insurance covers only the building structure and does not cover tenant property or liability. Proof of insurance may be required for lease renewal."""
    },
    {
        "section": "14.0 Common Areas",
        "content": """Common areas including hallways, laundry rooms, gym, and pool are for resident use only. These areas must be kept clean and orderly. Pool hours are 6:00 AM to 10:00 PM. Gym access requires registration and signed waiver. Children under 16 must be supervised in all common areas."""
    },
]


def get_all_sections():
    """Get all lease sections as a list of dicts."""
    return SAMPLE_LEASE_SECTIONS


def get_sections_by_topic(topic: str):
    """Get lease sections related to a specific topic."""
    topic_lower = topic.lower()
    matching = []
    
    for section in SAMPLE_LEASE_SECTIONS:
        if topic_lower in section["section"].lower() or topic_lower in section["content"].lower():
            matching.append(section)
    
    return matching
