"""
Service for managing verified lawyers, advocates, and NALSA legal aid counsels.
Includes in-memory dataset with persistent consultation appointment storage in SQLite.
"""

import os
import sqlite3
import logging
from typing import List, Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger("LegalSaathi")

DB_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "data"))
DB_PATH = os.path.join(DB_DIR, "consultations.db")

LAWYERS_DATA: List[Dict[str, Any]] = [
    {
        "id": "lawyer-1",
        "name": "Adv. Rajeshwar Rao",
        "title": "Senior Advocate",
        "bar_council_id": "D/1482/2005",
        "state_bar": "Bar Council of Delhi",
        "experience_years": 21,
        "court_of_practice": "Supreme Court of India & Delhi High Court",
        "city": "New Delhi",
        "state": "Delhi",
        "specializations": ["Criminal Defense", "BNS & BNSS 2023", "Bail & Appeals", "Constitutional Law"],
        "languages": ["English", "Hindi"],
        "phone": "+91 98112 34567",
        "email": "adv.rajeshwar.rao@delhibar.org",
        "office_address": "Chamber 42, Supreme Court Lawyers Chambers, Bhagwan Das Road, New Delhi - 110001",
        "rating": 4.9,
        "cases_handled": 184,
        "consultation_fee": "₹1,000 / Consultation (Free for BPL Cardholders)",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Video Call", "Phone Call"],
        "bio": "Specialized in criminal defense and constitutional matters with over two decades of trial and appellate practice. Expert on the transition from IPC/CrPC to the Bharatiya Nyaya Sanhita (BNS) 2023.",
        "availability": "Available Today (10:00 AM - 6:00 PM)"
    },
    {
        "id": "lawyer-2",
        "name": "Adv. Meenakshi Sundaram",
        "title": "Advocate & Legal Consultant",
        "bar_council_id": "KAR/2190/2012",
        "state_bar": "Karnataka State Bar Council",
        "experience_years": 14,
        "court_of_practice": "High Court of Karnataka & City Civil Court Bengaluru",
        "city": "Bengaluru",
        "state": "Karnataka",
        "specializations": ["Land & Property Disputes", "Real Estate & RERA", "Civil Litigation", "Tenancy & Contracts"],
        "languages": ["Kannada", "English", "Hindi"],
        "phone": "+91 98450 78912",
        "email": "adv.meenakshi@karnatakabar.in",
        "office_address": "3rd Floor, Cauvery Bhavan Complex, KG Road, Gandhi Nagar, Bengaluru - 560009",
        "rating": 4.8,
        "cases_handled": 140,
        "consultation_fee": "₹600 / Consultation (Free for Senior Citizens)",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Video Call"],
        "bio": "Extensive experience in Karnataka land revenue laws, title deed verifications, partition suits, and builder-buyer dispute resolutions before Karnataka RERA.",
        "availability": "Available Tomorrow (11:00 AM - 5:00 PM)"
    },
    {
        "id": "lawyer-3",
        "name": "Adv. Ananya Deshmukh",
        "title": "NALSA Empaneled Legal Aid Counsel",
        "bar_council_id": "MAH/3410/2015",
        "state_bar": "Bar Council of Maharashtra & Goa",
        "experience_years": 10,
        "court_of_practice": "Bombay High Court & Mumbai District Court",
        "city": "Mumbai",
        "state": "Maharashtra",
        "specializations": ["Women's Rights", "Domestic Violence Act", "Family & Matrimonial Law", "Child Custody"],
        "languages": ["Hindi", "Marathi", "English"],
        "phone": "+91 99201 56789",
        "email": "legal.aid.ananya@nalsa.gov.in",
        "office_address": "NALSA Legal Aid Centre, Room 14, City Civil Court Annex, Fort, Mumbai - 400001",
        "rating": 5.0,
        "cases_handled": 220,
        "consultation_fee": "100% Free Legal Aid (NALSA 15100 Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Designated legal aid advocate under National Legal Services Authority (NALSA) and DLSA. Provides free, dignified legal representation for women, children, and underprivileged citizens.",
        "availability": "Available Today (10:00 AM - 5:00 PM)"
    },
    {
        "id": "lawyer-4",
        "name": "Adv. Arvind Swaminathan",
        "title": "Advocate - Cyber & Commercial Law",
        "bar_council_id": "TN/1844/2014",
        "state_bar": "Bar Council of Tamil Nadu & Puducherry",
        "experience_years": 12,
        "court_of_practice": "Madras High Court & State Consumer Commission",
        "city": "Chennai",
        "state": "Tamil Nadu",
        "specializations": ["Consumer Protection", "Cyber Crime & IT Act", "Online Banking Fraud", "E-Commerce Disputes"],
        "languages": ["English", "Tamil", "Hindi"],
        "phone": "+91 94440 23456",
        "email": "arvind.consumerlaw@chennaibar.org",
        "office_address": "88 Armenian Street, George Town, Parrys, Chennai - 600001",
        "rating": 4.9,
        "cases_handled": 112,
        "consultation_fee": "₹500 / Phone & Video Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["Phone Call", "Video Call", "In-Person"],
        "bio": "Expert in Consumer Protection Act 2019 claims, national consumer helpline disputes, UPI / credit card financial fraud recovery, and data protection.",
        "availability": "Available Today (2:00 PM - 7:00 PM)"
    },
    {
        "id": "lawyer-5",
        "name": "Adv. Kavitha Narayanan",
        "title": "DLSA Legal Aid Panel Counsel",
        "bar_council_id": "KAR/4512/2018",
        "state_bar": "Karnataka State Bar Council",
        "experience_years": 8,
        "court_of_practice": "District Legal Services Authority (DLSA) Bengaluru & JMFC Court",
        "city": "Bengaluru",
        "state": "Karnataka",
        "specializations": ["Cheque Bounce (NI Act 138)", "Consumer Redressal", "Lok Adalat Settlements", "Wage Claims"],
        "languages": ["Kannada", "English", "Telugu"],
        "phone": "+91 97411 88234",
        "email": "adv.kavitha.dlsa@karnataka.gov.in",
        "office_address": "District Court Complex, Bengaluru Rural, Yelahanka Road, Bengaluru - 560064",
        "rating": 4.8,
        "cases_handled": 135,
        "consultation_fee": "100% Free Legal Aid (DLSA Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call"],
        "bio": "Empaneled with the Karnataka State Legal Services Authority. Represents clients before Lok Adalats and Magistrate courts with focus on fast, amicable settlements and unrepresented citizens.",
        "availability": "Available Today (10:00 AM - 4:30 PM)"
    },
    {
        "id": "lawyer-6",
        "name": "Adv. Harpreet Singh Gill",
        "title": "Advocate - Labor & Employment Law",
        "bar_council_id": "P&H/1029/2009",
        "state_bar": "Bar Council of Punjab & Haryana",
        "experience_years": 16,
        "court_of_practice": "Punjab and Haryana High Court & Industrial Tribunal",
        "city": "Chandigarh",
        "state": "Punjab & Haryana",
        "specializations": ["Labor & Industrial Disputes", "Salary Recovery", "Wrongful Termination", "Workplace Safety"],
        "languages": ["Hindi", "Punjabi", "English"],
        "phone": "+91 98765 43210",
        "email": "harpreet.gill@chdbar.co.in",
        "office_address": "Chamber 218, High Court Bar Association, Sector 1, Chandigarh - 160001",
        "rating": 4.7,
        "cases_handled": 98,
        "consultation_fee": "₹750 / Consultation (Initial 15 mins free)",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Video Call", "Phone Call"],
        "bio": "Deeply versed in Payment of Wages Act, Industrial Disputes Act, gratuity claims, and modern IT employee non-compete / unpaid stipend dispute cases.",
        "availability": "Available Tomorrow (11:00 AM - 6:00 PM)"
    },
    {
        "id": "lawyer-7",
        "name": "Adv. Vikramaditya Sen",
        "title": "Advocate - Criminal & Constitutional Law",
        "bar_council_id": "WB/782/2007",
        "state_bar": "Bar Council of West Bengal",
        "experience_years": 18,
        "court_of_practice": "Calcutta High Court & City Sessions Court",
        "city": "Kolkata",
        "state": "West Bengal",
        "specializations": ["Criminal Defense", "Writ Petitions (Habeas Corpus)", "Cyber Crime", "Police Harassment & FIR"],
        "languages": ["Bengali", "Hindi", "English"],
        "phone": "+91 98300 12398",
        "email": "vikram.sen@calcuttahighcourt.nic.in",
        "office_address": "10 Old Post Office Street, 2nd Floor, Esplanade, Kolkata - 700001",
        "rating": 4.9,
        "cases_handled": 160,
        "consultation_fee": "₹1,000 / Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Video Call"],
        "bio": "High Court advocate handling bail proceedings, criminal revisions under BNSS 2023, anti-corruption matters, and writ petitions upholding civil liberties.",
        "availability": "Available Today (3:00 PM - 8:00 PM)"
    },
    {
        "id": "lawyer-8",
        "name": "Adv. Mohammed Farooq Ali",
        "title": "Cyber Law & Financial Crimes Specialist",
        "bar_council_id": "TS/981/2016",
        "state_bar": "Bar Council of Telangana",
        "experience_years": 9,
        "court_of_practice": "High Court for the State of Telangana & NCLT",
        "city": "Hyderabad",
        "state": "Telangana",
        "specializations": ["Cyber Crime & IT Act", "Online Banking Fraud", "Cryptocurrency Frauds", "Consumer Protection"],
        "languages": ["English", "Hindi", "Telugu", "Urdu"],
        "phone": "+91 98661 45678",
        "email": "farooq.ali@hyderabadbar.in",
        "office_address": "402 Royal Heritage Tower, Lakdikapul, Hyderabad - 500004",
        "rating": 4.9,
        "cases_handled": 88,
        "consultation_fee": "₹500 / Consultation (Video Call / Phone)",
        "is_legal_aid": False,
        "consultation_modes": ["Video Call", "Phone Call", "In-Person"],
        "bio": "Certified cyber law specialist. Assists victims of loan app harassment, digital arrest scams, unauthorized UPI transactions, and identity theft before Cyber Crime police and courts.",
        "availability": "Available Today (10:00 AM - 7:00 PM)"
    },
    {
        "id": "lawyer-9",
        "name": "Adv. Sunita Jaiswal",
        "title": "DSLSA Legal Aid Panel Counsel",
        "bar_council_id": "D/2903/2013",
        "state_bar": "Bar Council of Delhi",
        "experience_years": 12,
        "court_of_practice": "Delhi State Legal Services Authority (DSLSA) & Saket Courts",
        "city": "New Delhi",
        "state": "Delhi",
        "specializations": ["Senior Citizen Welfare", "Maintenance & Parents Act", "Family Law", "Free Legal Aid"],
        "languages": ["Hindi", "English"],
        "phone": "+91 98104 99123",
        "email": "sunita.dslsa@delhigov.in",
        "office_address": "DSLSA Front Office, Ground Floor, Saket District Court Complex, New Delhi - 110017",
        "rating": 5.0,
        "cases_handled": 195,
        "consultation_fee": "100% Free Legal Aid (DSLSA 15100 Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Dedicated public defender and legal aid counsel empaneled with DSLSA. Advocates for elderly rights, maintenance orders for senior citizens, and matrimonial mediation.",
        "availability": "Available Today (10:00 AM - 4:00 PM)"
    },
    {
        "id": "lawyer-10",
        "name": "Adv. Bhavesh K. Patel",
        "title": "Senior Advocate & Commercial Litigator",
        "bar_council_id": "G/1984/2010",
        "state_bar": "Bar Council of Gujarat",
        "experience_years": 15,
        "court_of_practice": "Gujarat High Court & Ahmedabad City Civil Court",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "specializations": ["Commercial Disputes", "RERA & Property Law", "Company Law & NCLT", "Cheque Bounce (NI Act 138)"],
        "languages": ["Gujarati", "Hindi", "English"],
        "phone": "+91 98250 34512",
        "email": "adv.bhavesh.patel@gujaratbar.org",
        "office_address": "Chamber 14, High Court Advocates Association, Sola, Ahmedabad - 380060",
        "rating": 4.9,
        "cases_handled": 165,
        "consultation_fee": "₹800 / Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Video Call", "Phone Call"],
        "bio": "Specialist in Gujarat RERA, commercial agreements, partnership deeds, and civil disputes across Ahmedabad and Surat with 15+ years of trial practice.",
        "availability": "Available Today (10:00 AM - 6:00 PM)"
    },
    {
        "id": "lawyer-11",
        "name": "Adv. Hiralben R. Joshi",
        "title": "Gujarat State Legal Services Authority (GSLSA) Empaneled Counsel",
        "bar_council_id": "G/3102/2016",
        "state_bar": "Bar Council of Gujarat",
        "experience_years": 9,
        "court_of_practice": "Gujarat State Legal Services Authority & Family Court Ahmedabad",
        "city": "Ahmedabad",
        "state": "Gujarat",
        "specializations": ["Women's Rights", "Domestic Violence Act", "Family & Matrimonial Law", "Free Legal Aid"],
        "languages": ["Gujarati", "Hindi", "English"],
        "phone": "+91 98791 22345",
        "email": "hiral.joshi.gslsa@gujarat.gov.in",
        "office_address": "GSLSA Legal Assistance Cell, High Court of Gujarat Complex, Sola, Ahmedabad - 380060",
        "rating": 5.0,
        "cases_handled": 145,
        "consultation_fee": "100% Free Legal Aid (GSLSA 15100 Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Empaneled legal aid advocate under GSLSA and NALSA. Offers free legal advice, court representation, and mediation for marginalized women, senior citizens, and destitute workers.",
        "availability": "Available Today (10:00 AM - 5:00 PM)"
    },
    {
        "id": "lawyer-12",
        "name": "Adv. Vishnu Namboothiri",
        "title": "Advocate - Constitutional & Civil Law",
        "bar_council_id": "K/1420/2008",
        "state_bar": "Bar Council of Kerala",
        "experience_years": 17,
        "court_of_practice": "High Court of Kerala & Ernakulam District Court",
        "city": "Kochi",
        "state": "Kerala",
        "specializations": ["Writ Petitions & Fundamental Rights", "Environmental & Land Law", "Service & Employment Law", "BNS & Criminal Appeals"],
        "languages": ["Malayalam", "English", "Tamil"],
        "phone": "+91 94471 56789",
        "email": "vishnu.namboothiri@keralabar.org",
        "office_address": "Advocate Chamber Complex, Near High Court of Kerala, Marine Drive, Kochi - 682031",
        "rating": 4.9,
        "cases_handled": 178,
        "consultation_fee": "₹700 / Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Video Call", "Phone Call"],
        "bio": "Appellate practitioner before the Kerala High Court with extensive experience in government service matters, public interest litigations, and penal appeals under BNSS 2023.",
        "availability": "Available Tomorrow (11:00 AM - 6:00 PM)"
    },
    {
        "id": "lawyer-13",
        "name": "Adv. Fathima Mary Varghese",
        "title": "Kerala State Legal Services Authority (KELSA) Panel Advocate",
        "bar_council_id": "K/2855/2015",
        "state_bar": "Bar Council of Kerala",
        "experience_years": 10,
        "court_of_practice": "KELSA Legal Aid Clinic & Thiruvananthapuram District Court",
        "city": "Thiruvananthapuram",
        "state": "Kerala",
        "specializations": ["Consumer Protection", "Motor Accident Claims (MACT)", "Senior Citizen Maintenance", "Free Legal Aid"],
        "languages": ["Malayalam", "English"],
        "phone": "+91 94950 12890",
        "email": "fathima.varghese.kelsa@kerala.gov.in",
        "office_address": "KELSA Niyamasahaya Bhavan, High Court Compound, Vanchiyoor, Thiruvananthapuram - 695035",
        "rating": 4.8,
        "cases_handled": 132,
        "consultation_fee": "100% Free Legal Aid (KELSA 15100 Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call"],
        "bio": "Committed to grassroot legal aid across Kerala. Specializes in quick compensation recovery under Motor Vehicles Act, maintenance awards for aging parents, and Lok Adalat settlements.",
        "availability": "Available Today (10:00 AM - 4:30 PM)"
    },
    {
        "id": "lawyer-14",
        "name": "Adv. Satyabrata Mohapatra",
        "title": "Senior Advocate - Criminal & Land Revenue",
        "bar_council_id": "O/1205/2006",
        "state_bar": "Odisha State Bar Council",
        "experience_years": 19,
        "court_of_practice": "Orissa High Court & Cuttack Civil Court",
        "city": "Cuttack",
        "state": "Odisha",
        "specializations": ["Criminal Defense", "Land Rights & Mutation", "BNS & BNSS 2023", "Police Inquiries & Bail"],
        "languages": ["Odia", "English", "Hindi"],
        "phone": "+91 94370 89123",
        "email": "adv.satyabrata.mohapatra@orissabar.in",
        "office_address": "Chamber 38, High Court Bar Association Building, Chandni Chowk, Cuttack - 753002",
        "rating": 4.9,
        "cases_handled": 190,
        "consultation_fee": "₹600 / Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Leading criminal and land rights counsel in Odisha. Proven track record in statutory bail under BNSS 2023, ancestral land partition suits, and agricultural tenancy rights.",
        "availability": "Available Today (3:00 PM - 7:00 PM)"
    },
    {
        "id": "lawyer-15",
        "name": "Adv. Priyadarshini Panda",
        "title": "Odisha State Legal Services Authority (OSLSA) Empaneled Advocate",
        "bar_council_id": "O/2418/2017",
        "state_bar": "Odisha State Bar Council",
        "experience_years": 8,
        "court_of_practice": "District Legal Services Authority (DLSA) & Bhubaneswar Sub-Divisional Court",
        "city": "Bhubaneswar",
        "state": "Odisha",
        "specializations": ["Tribal & Forest Rights", "Women & Child Protection", "Consumer Redressal", "Free Legal Aid"],
        "languages": ["Odia", "Hindi", "English"],
        "phone": "+91 94382 45678",
        "email": "priyadarshini.oslsa@odisha.gov.in",
        "office_address": "District Legal Services Authority Office, District Court Complex, BJB Nagar, Bhubaneswar - 751014",
        "rating": 5.0,
        "cases_handled": 118,
        "consultation_fee": "100% Free Legal Aid (OSLSA 15100 Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Empaneled with OSLSA and NALSA. Champions the rights of tribal communities, unorganized laborers, victims of domestic atrocities, and consumers cheated by local lenders.",
        "availability": "Available Today (10:00 AM - 4:00 PM)"
    },
    {
        "id": "lawyer-16",
        "name": "Adv. Gurpreet Kaur Sandhu",
        "title": "Punjab State Legal Services Authority (PULSA) Panel Counsel",
        "bar_council_id": "P&H/2115/2016",
        "state_bar": "Bar Council of Punjab & Haryana",
        "experience_years": 9,
        "court_of_practice": "DLSA Amritsar & Punjab & Haryana High Court",
        "city": "Amritsar",
        "state": "Punjab",
        "specializations": ["NRI Matrimonial Abandonment", "Agricultural Land & Tenancy", "Women's Safety", "Free Legal Aid"],
        "languages": ["Punjabi", "Hindi", "English"],
        "phone": "+91 98880 77123",
        "email": "gurpreet.sandhu.pulsa@punjab.gov.in",
        "office_address": "DLSA Front Office, District & Sessions Court Complex, Court Road, Amritsar - 143001",
        "rating": 4.9,
        "cases_handled": 152,
        "consultation_fee": "100% Free Legal Aid (PULSA 15100 Empaneled)",
        "is_legal_aid": True,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Specialist in NRI spouse abandonment, Punjab agricultural land partition disputes, maintenance petitions, and free pro-bono representation under NALSA 15100.",
        "availability": "Available Today (10:00 AM - 5:00 PM)"
    },
    {
        "id": "lawyer-17",
        "name": "Adv. Jaswinder Singh Dhillon",
        "title": "Advocate - Cyber Crime & Commercial Law",
        "bar_council_id": "P&H/1890/2012",
        "state_bar": "Bar Council of Punjab & Haryana",
        "experience_years": 13,
        "court_of_practice": "Ludhiana District & Sessions Court",
        "city": "Ludhiana",
        "state": "Punjab",
        "specializations": ["Cyber Crime & IT Act", "Online Banking Fraud", "Business & Trade Contracts", "Consumer Protection"],
        "languages": ["Punjabi", "English", "Hindi"],
        "phone": "+91 98150 99876",
        "email": "jaswinder.dhillon@ludhianabar.org",
        "office_address": "SCO 45, Feroze Gandhi Market, Ludhiana - 141001",
        "rating": 4.8,
        "cases_handled": 120,
        "consultation_fee": "₹500 / Phone & Video Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["Phone Call", "Video Call", "In-Person"],
        "bio": "Provides quick legal intervention in cyber extortion, counterfeit trade disputes, and recovery of frozen bank accounts under IT Act 2000.",
        "availability": "Available Tomorrow (10:00 AM - 6:00 PM)"
    },
    {
        "id": "lawyer-18",
        "name": "Adv. Manishbhai D. Mehta",
        "title": "Advocate - Labor & Industrial Disputes",
        "bar_council_id": "G/2230/2011",
        "state_bar": "Bar Council of Gujarat",
        "experience_years": 14,
        "court_of_practice": "Surat District Court & Labor Tribunal",
        "city": "Surat",
        "state": "Gujarat",
        "specializations": ["Labor & Industrial Disputes", "Salary Recovery", "Factory & Workplace Safety", "Tenancy & Contracts"],
        "languages": ["Gujarati", "Hindi", "English"],
        "phone": "+91 98241 66543",
        "email": "manish.mehta@suratbar.org",
        "office_address": "Chamber 19, District Court Compound, Athwalines, Surat - 395001",
        "rating": 4.8,
        "cases_handled": 138,
        "consultation_fee": "₹500 / Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Phone Call"],
        "bio": "Experienced advocate assisting textile and diamond industry workers with unpaid wage claims, gratuity settlements, and industrial tribunal hearings in Surat.",
        "availability": "Available Today (2:00 PM - 7:00 PM)"
    },
    {
        "id": "lawyer-19",
        "name": "Adv. Anjali S. Nair",
        "title": "Advocate - Cyber Crime & Consumer Rights",
        "bar_council_id": "K/3120/2017",
        "state_bar": "Bar Council of Kerala",
        "experience_years": 8,
        "court_of_practice": "District Consumer Commission Kozhikode & Kerala High Court",
        "city": "Kozhikode",
        "state": "Kerala",
        "specializations": ["Cyber Crime & IT Act", "Consumer Protection", "E-Commerce Disputes", "Online Banking Fraud"],
        "languages": ["Malayalam", "English"],
        "phone": "+91 94460 33456",
        "email": "adv.anjali.nair@keralabar.org",
        "office_address": "Court View Enclave, Wayanad Road, Kozhikode - 673001",
        "rating": 4.9,
        "cases_handled": 94,
        "consultation_fee": "₹500 / Phone & Video Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["Video Call", "Phone Call", "In-Person"],
        "bio": "Actively defends consumers against unfair trade practices and represents victims of online scams, fake job offers, and credit card frauds across Northern Kerala.",
        "availability": "Available Today (11:00 AM - 6:00 PM)"
    },
    {
        "id": "lawyer-20",
        "name": "Adv. Debashish Mishra",
        "title": "Advocate - Consumer Redressal & Labor Welfare",
        "bar_council_id": "O/1980/2013",
        "state_bar": "Odisha State Bar Council",
        "experience_years": 12,
        "court_of_practice": "District Consumer Disputes Redressal Commission Sundargarh",
        "city": "Rourkela",
        "state": "Odisha",
        "specializations": ["Consumer Protection", "Labor & Industrial Disputes", "Cheque Bounce (NI Act 138)", "Insurance Claim Disputes"],
        "languages": ["Odia", "Hindi", "English"],
        "phone": "+91 94372 11998",
        "email": "debashish.mishra@orissabar.in",
        "office_address": "Civil Township, Near District Court, Rourkela - 769004",
        "rating": 4.8,
        "cases_handled": 115,
        "consultation_fee": "₹500 / Consultation",
        "is_legal_aid": False,
        "consultation_modes": ["In-Person", "Phone Call", "Video Call"],
        "bio": "Represents steel plant employees and local consumers in disputed insurance claims, delayed medical reimbursements, and defective goods litigation.",
        "availability": "Available Tomorrow (10:00 AM - 5:00 PM)"
    }
]


def _init_consultations_db():
    os.makedirs(DB_DIR, exist_ok=True)
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS consultations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reference_id TEXT UNIQUE NOT NULL,
                lawyer_id TEXT NOT NULL,
                lawyer_name TEXT NOT NULL,
                citizen_name TEXT NOT NULL,
                citizen_phone TEXT NOT NULL,
                citizen_email TEXT,
                preferred_date TEXT NOT NULL,
                preferred_mode TEXT NOT NULL,
                case_summary TEXT NOT NULL,
                urgency TEXT DEFAULT 'Normal',
                status TEXT DEFAULT 'Confirmed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)
        conn.commit()


_init_consultations_db()


def list_lawyers(
    query: Optional[str] = None,
    specialization: Optional[str] = None,
    city: Optional[str] = None,
    court: Optional[str] = None,
    language: Optional[str] = None,
    legal_aid_only: bool = False
) -> Dict[str, Any]:
    filtered = LAWYERS_DATA

    if legal_aid_only:
        filtered = [l for l in filtered if l.get("is_legal_aid") is True]

    if city and city != "All":
        filtered = [l for l in filtered if l.get("city", "").lower() == city.lower()]

    if language and language != "All":
        filtered = [
            l for l in filtered
            if any(language.lower() in lang.lower() for lang in l.get("languages", []))
        ]

    if specialization and specialization != "All":
        filtered = [
            l for l in filtered
            if any(specialization.lower() in s.lower() for s in l.get("specializations", []))
        ]

    if court and court != "All":
        filtered = [l for l in filtered if court.lower() in l.get("court_of_practice", "").lower()]

    if query:
        q = query.strip().lower()
        filtered = [
            l for l in filtered
            if (
                q in l.get("name", "").lower()
                or q in l.get("city", "").lower()
                or q in l.get("court_of_practice", "").lower()
                or q in l.get("bar_council_id", "").lower()
                or any(q in s.lower() for s in l.get("specializations", []))
                or any(q in lang.lower() for lang in l.get("languages", []))
                or q in l.get("bio", "").lower()
            )
        ]

    # Collect available filter options
    all_cities = sorted(list({l["city"] for l in LAWYERS_DATA}))
    all_specializations = sorted(list({s for l in LAWYERS_DATA for s in l["specializations"]}))
    all_languages = sorted(list({lang for l in LAWYERS_DATA for lang in l.get("languages", [])}))

    return {
        "lawyers": filtered,
        "total": len(filtered),
        "available_cities": all_cities,
        "available_specializations": all_specializations,
        "available_languages": all_languages
    }


def get_lawyer_by_id(lawyer_id: str) -> Optional[Dict[str, Any]]:
    for l in LAWYERS_DATA:
        if l["id"] == lawyer_id:
            return l
    return None


def book_consultation(booking_data: Dict[str, Any]) -> Dict[str, Any]:
    _init_consultations_db()
    lawyer_id = booking_data.get("lawyer_id", "")
    lawyer = get_lawyer_by_id(lawyer_id)
    lawyer_name = lawyer["name"] if lawyer else booking_data.get("lawyer_name", "Advocate")

    ref_id = f"LS-ADV-{datetime.now().strftime('%Y%m%d')}-{os.urandom(3).hex().upper()}"
    citizen_name = booking_data.get("citizen_name", "Citizen").strip()
    citizen_phone = booking_data.get("citizen_phone", "").strip()
    citizen_email = booking_data.get("citizen_email", "")
    preferred_date = booking_data.get("preferred_date", datetime.now().strftime("%Y-%m-%d"))
    preferred_mode = booking_data.get("preferred_mode", "Phone Call")
    case_summary = booking_data.get("case_summary", "").strip()
    urgency = booking_data.get("urgency", "Normal")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("""
            INSERT INTO consultations (
                reference_id, lawyer_id, lawyer_name, citizen_name, citizen_phone,
                citizen_email, preferred_date, preferred_mode, case_summary, urgency
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            ref_id, lawyer_id, lawyer_name, citizen_name, citizen_phone,
            citizen_email, preferred_date, preferred_mode, case_summary, urgency
        ))
        conn.commit()

    return {
        "success": True,
        "reference_id": ref_id,
        "message": f"Consultation successfully requested with {lawyer_name}. An advocate representative will contact you via {preferred_mode}.",
        "appointment_details": {
            "reference_id": ref_id,
            "lawyer_name": lawyer_name,
            "citizen_name": citizen_name,
            "preferred_date": preferred_date,
            "preferred_mode": preferred_mode,
            "status": "Confirmed (Pending Call)",
            "urgency": urgency
        }
    }
