from flask import Flask, request, render_template_string, make_response
from weasyprint import HTML
import datetime
import os
import re
import json

app = Flask(__name__)

STATES = {
    'AL': 'Alabama', 'AK': 'Alaska', 'AZ': 'Arizona', 'AR': 'Arkansas', 'CA': 'California',
    'CO': 'Colorado', 'CT': 'Connecticut', 'DE': 'Delaware', 'FL': 'Florida', 'GA': 'Georgia',
    'HI': 'Hawaii', 'ID': 'Idaho', 'IL': 'Illinois', 'IN': 'Indiana', 'IA': 'Iowa',
    'KS': 'Kansas', 'KY': 'Kentucky', 'LA': 'Louisiana', 'ME': 'Maine', 'MD': 'Maryland',
    'MA': 'Massachusetts', 'MI': 'Michigan', 'MN': 'Minnesota', 'MS': 'Mississippi', 'MO': 'Missouri',
    'MT': 'Montana', 'NE': 'Nebraska', 'NV': 'Nevada', 'NH': 'New Hampshire', 'NJ': 'New Jersey',
    'NM': 'New Mexico', 'NY': 'New York', 'NC': 'North Carolina', 'ND': 'North Dakota', 'OH': 'Ohio',
    'OK': 'Oklahoma', 'OR': 'Oregon', 'PA': 'Pennsylvania', 'RI': 'Rhode Island', 'SC': 'South Carolina',
    'SD': 'South Dakota', 'TN': 'Tennessee', 'TX': 'Texas', 'UT': 'Utah', 'VT': 'Vermont',
    'VA': 'Virginia', 'WA': 'Washington', 'WV': 'West Virginia', 'WI': 'Wisconsin', 'WY': 'Wyoming'
}

AG_DATA = {
    "ALABAMA": {"attn": "ATTN: STEVE MARSHALL", "addr": "501 WASHINGTON AVE, MONTGOMERY, AL 36104"},
    "ALASKA": {"attn": "ATTN: TREG TAYLOR", "addr": "1031 W 4TH AVE, SUITE 200, ANCHORAGE, AK 99501"},
    "ARIZONA": {"attn": "ATTN: KRIS MAYES", "addr": "2005 N CENTRAL AVE, PHOENIX, AZ 85004"},
    "ARKANSAS": {"attn": "ATTN: TIM GRIFFIN", "addr": "323 CENTER ST, SUITE 200, LITTLE ROCK, AR 72201"},
    "CALIFORNIA": {"attn": "ATTN: ROB BONTA", "addr": "1300 I STREET, SACRAMENTO, CA 95814"},
    "COLORADO": {"attn": "ATTN: PHILIP WEISER", "addr": "1300 BROADWAY, SUITE 1050, DENVER, CO 80203"},
    "CONNECTICUT": {"attn": "ATTN: WILLIAM TONG", "addr": "165 CAPITOL AVENUE, HARTFORD, CT 06106"},
    "DELAWARE": {"attn": "ATTN: KATHY JENNINGS", "addr": "820 N FRENCH ST, WILMINGTON, DE 19801"},
    "FLORIDA": {"attn": "ATTN: ASHLEY MOODY", "addr": "400 S MONROE ST, TALLAHASSEE, FL 32399"},
    "GEORGIA": {"attn": "ATTN: CHRIS CARR", "addr": "40 CAPITOL SQ SW, ATLANTA, GA 30334"},
    "HAWAII": {"attn": "ATTN: ANNE LOPEZ", "addr": "425 QUEEN ST, HONOLULU, HI 96813"},
    "IDAHO": {"attn": "ATTN: RAUL LABRADOR", "addr": "700 W STATE ST, BOISE, ID 83702"},
    "ILLINOIS": {"attn": "ATTN: KWAME RAOUL", "addr": "100 W RANDOLPH ST, CHICAGO, IL 60601"},
    "INDIANA": {"attn": "ATTN: TODD ROKITA", "addr": "302 W WASHINGTON ST, INDIANAPOLIS, IN 46204"},
    "IOWA": {"attn": "ATTN: BRENNA BIRD", "addr": "1305 E WALNUT ST, DES MOINES, IA 50319"},
    "KANSAS": {"attn": "ATTN: KRIS KOBACH", "addr": "120 SW 10TH AVE, TOPEKA, KS 66612"},
    "KENTUCKY": {"attn": "ATTN: DANIEL CAMERON", "addr": "700 CAPITOL AVE, FRANKFORT, KY 40601"},
    "LOUISIANA": {"attn": "ATTN: JEFF LANDRY", "addr": "1885 N 3RD ST, BATON ROUGE, LA 70802"},
    "MAINE": {"attn": "ATTN: AARON FREY", "addr": "6 STATE HOUSE STA, AUGUSTA, ME 04333"},
    "MARYLAND": {"attn": "ATTN: ANTHONY BROWN", "addr": "200 ST PAUL PL, BALTIMORE, MD 21202"},
    "MASSACHUSETTS": {"attn": "ATTN: ANDREA CAMPBELL", "addr": "1 ASHBURTON PL, BOSTON, MA 02108"},
    "MICHIGAN": {"attn": "ATTN: DANA NESSEL", "addr": "525 W OTTAWA ST, LANSING, MI 48913"},
    "MINNESOTA": {"attn": "ATTN: KEITH ELLISON", "addr": "445 MINNESOTA ST, ST PAUL, MN 55101"},
    "MISSISSIPPI": {"attn": "ATTN: LYNN FITCH", "addr": "550 HIGH ST, JACKSON, MS 39201"},
    "MISSOURI": {"attn": "ATTN: ANDREW BAILEY", "addr": "207 W HIGH ST, JEFFERSON CITY, MO 65101"},
    "MONTANA": {"attn": "ATTN: AUSTIN KNUDSEN", "addr": "215 N SANDERS ST, HELENA, MT 59601"},
    "NEBRASKA": {"attn": "ATTN: MIKE HILGERS", "addr": "2115 STATE CAPITOL, LINCOLN, NE 68509"},
    "NEVADA": {"attn": "ATTN: AARON FORD", "addr": "100 N CARSON ST, CARSON CITY, NV 89701"},
    "NEW HAMPSHIRE": {"attn": "ATTN: JOHN FORMELLA", "addr": "33 CAPITOL ST, CONCORD, NH 03301"},
    "NEW JERSEY": {"attn": "ATTN: MATTHEW PLATKIN", "addr": "25 MARKET ST, TRENTON, NJ 08625"},
    "NEW MEXICO": {"attn": "ATTN: RAUL TORREZ", "addr": "408 GALISTEO ST, SANTA FE, NM 87501"},
    "NEW YORK": {"attn": "ATTN: LETITIA JAMES", "addr": "28 LIBERTY ST, NEW YORK, NY 10005"},
    "NORTH CAROLINA": {"attn": "ATTN: JOSH STEIN", "addr": "114 W EDENTON ST, RALEIGH, NC 27603"},
    "NORTH DAKOTA": {"attn": "ATTN: DREW WRIGLEY", "addr": "600 E BOULEVARD AVE, BISMARCK, ND 58505"},
    "OHIO": {"attn": "ATTN: DAVE YOST", "addr": "30 E BROAD ST, COLUMBUS, OH 43215"},
    "OKLAHOMA": {"attn": "ATTN: GENTNER DRUMMOND", "addr": "313 NE 21ST ST, OKLAHOMA CITY, OK 73105"},
    "OREGON": {"attn": "ATTN: ELLEN ROSENBLUM", "addr": "1162 COURT ST NE, SALEM, OR 97301"},
    "PENNSYLVANIA": {"attn": "ATTN: MICHELLE HENRY", "addr": "16TH FLOOR, STRAWBERRY SQUARE, HARRISBURG, PA 17120"},
    "RHODE ISLAND": {"attn": "ATTN: PETER NERONHA", "addr": "150 S MAIN ST, PROVIDENCE, RI 02903"},
    "SOUTH CAROLINA": {"attn": "ATTN: ALAN WILSON", "addr": "1000 ASSEMBLY ST, COLUMBIA, SC 29201"},
    "SOUTH DAKOTA": {"attn": "ATTN: MARTY JACKLEY", "addr": "1302 E HWY 14, PIERRE, SD 57501"},
    "TENNESSEE": {"attn": "ATTN: JONATHAN SKRMETTI", "addr": "500 CHARLOTTE AVE, NASHVILLE, TN 37243"},
    "TEXAS": {"attn": "ATTN: KEN PAXTON", "addr": "300 W 15TH ST, AUSTIN, TX 78701"},
    "UTAH": {"attn": "ATTN: SEAN REYES", "addr": "350 N STATE ST, SALT LAKE CITY, UT 84114"},
    "VERMONT": {"attn": "ATTN: CHARITY CLARK", "addr": "109 STATE ST, MONTPELIER, VT 05609"},
    "VIRGINIA": {"attn": "ATTN: JASON MIYARES", "addr": "202 N 9TH ST, RICHMOND, VA 23219"},
    "WASHINGTON": {"attn": "ATTN: BOB FERGUSON", "addr": "1125 WASHINGTON ST SE, OLYMPIA, WA 98501"},
    "WEST VIRGINIA": {"attn": "ATTN: PATRICK MORRISEY", "addr": "1900 KANAWHA BLVD E, CHARLESTON, WV 25305"},
    "WISCONSIN": {"attn": "ATTN: JOSH KAUL", "addr": "17 W MAIN ST, MADISON, WI 53703"},
    "WYOMING": {"attn": "ATTN: BRIDGET HILL", "addr": "109 STATE CAPITOL, CHEYENNE, WY 82002"}
}

FORM_HTML = """
<!DOCTYPE html>
<html>
<head>
    <title>Legal Letter Generator</title>
    <script>
        var agData = {{ ag_data_json | safe }};

        function loadPreset() {
            var preset = document.getElementById("preset").value;
            
            // --- LOAD JOSEPH ---
            if (preset === "joseph") {
                document.getElementById("first_name").value = "Joseph";
                document.getElementById("middle_name").value = "Piceno";
                document.getElementById("last_name").value = "Salazar";
                document.getElementById("sender_address").value = "4216 S Mooney Blvd # 322";
                document.getElementById("sender_city").value = "Visalia";
                document.getElementById("sender_zip").value = "93277";
                document.getElementById("sender_email").value = "airos52@gmail.com";
                document.getElementById("sender_phone").value = "5597976935";
                document.getElementById("prior_date_1").value = "Nov 1, 2026";
                document.getElementById("prior_date_2").value = "Oct 15, 2026";
                document.getElementById("dob").value = "08-29-1982";
                document.getElementById("ssn_last4").value = "3443";
                document.getElementById("account_ending").value = "2950";
                document.getElementById("balance").value = "13399.85";
                document.getElementById("resurgent_id").value = "852619913";
            }

            // --- LOAD SARAH ---
            if (preset === "sarah") {
                document.getElementById("first_name").value = "Sarah";
                document.getElementById("middle_name").value = "Rose";
                document.getElementById("last_name").value = "Salazar";
                document.getElementById("sender_address").value = "4216 S Mooney Blvd # 322";
                document.getElementById("sender_city").value = "Visalia";
                document.getElementById("sender_zip").value = "93277";
                document.getElementById("sender_email").value = "sarah.salazar511@gmail.com";
                document.getElementById("sender_phone").value = "5598161401";
                document.getElementById("prior_date_1").value = "Nov 1, 2026";
                document.getElementById("prior_date_2").value = "Oct 15, 2026";
                document.getElementById("dob").value = "8-27-1980";
                document.getElementById("ssn_last4").value = "8830";
                document.getElementById("account_ending").value = "";
                document.getElementById("balance").value = "";
                document.getElementById("resurgent_id").value = "";
            }
            
            // --- COLLECTORS ---
            if (preset === "resurgent") {
                document.getElementById("collector_name").value = "Resurgent Capital Services";
                document.getElementById("collector_title").value = "Attn: Bryan Faliero, President";
                document.getElementById("collector_address").value = "P.O. Box 10497";
                document.getElementById("collector_city_state_zip").value = "Greenville, SC 29603";
                document.getElementById("collector_name_2").value = "LVNV Funding LLC";
                document.getElementById("collector_title_2").value = "";
                document.getElementById("collector_address_2").value = "";
                document.getElementById("collector_city_state_zip_2").value = "";
                document.getElementById("ag_state").value = "SOUTH CAROLINA";
                updateAG();
            }
            
            if (preset === "cavalry") {
                document.getElementById("collector_name").value = "Cavalry SPV I, LLC";
                document.getElementById("collector_title").value = "Attn: Legal Department";
                document.getElementById("collector_address").value = "1 American Lane, Suite 220";
                document.getElementById("collector_city_state_zip").value = "Greenwich, CT 06831";
                document.getElementById("collector_name_2").value = "Mandarich Law Group, LLP";
                document.getElementById("collector_title_2").value = "Attn: Litigation Department";
                document.getElementById("collector_address_2").value = "6300 Canoga Avenue, Suite 1700";
                document.getElementById("collector_city_state_zip_2").value = "Woodland Hills, CA 91367";
                document.getElementById("ag_state").value = "CONNECTICUT";
                updateAG();
            }
            
            if (preset === "midland") {
                document.getElementById("collector_name").value = "Midland Credit Management, Inc.";
                document.getElementById("collector_title").value = "Attn: Legal Department";
                document.getElementById("collector_address").value = "350 Camino De La Reina, Suite 300";
                document.getElementById("collector_city_state_zip").value = "San Diego, CA 92108";
                document.getElementById("collector_name_2").value = "";
                document.getElementById("collector_title_2").value = "";
                document.getElementById("collector_address_2").value = "";
                document.getElementById("collector_city_state_zip_2").value = "";
                document.getElementById("ag_state").value = "CALIFORNIA";
                updateAG();
            }
        }

        function updateAG() {
            var state = document.getElementById("ag_state").value;
            if (agData[state]) {
                document.getElementById("ag_attn").value = agData[state].attn;
                document.getElementById("ag_address").value = agData[state].addr;
            }
        }
    </script>
</head>
<body style="font-family: sans-serif; max-width: 700px; margin: 40px auto;">
    <h2>Generate Legal Letter</h2>
    
    <div style="background: #f0f8ff; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
        <label><strong>Quick Presets:</strong></label><br>
        <select id="preset" onchange="loadPreset()" style="padding: 8px; width: 100%; font-size: 16px;">
            <option value="">-- Select to Auto-fill --</option>
            <option value="joseph">Load Joseph</option>
            <option value="sarah">Load Sarah</option>
            <option disabled>-------------------</option>
            <option value="resurgent">Load Resurgent / LVNV Funding</option>
            <option value="cavalry">Load Cavalry / Mandarich Law Group</option>
            <option value="midland">Load Midland Credit Management</option>
        </select>
    </div>

    <form method="POST" action="/generate" target="_blank">
        
        <h3>1. Your Details</h3>
        <label>First Name:</label><br>
        <input type="text" id="first_name" name="first_name" required><br><br>
        <label>Middle Name:</label><br>
        <input type="text" id="middle_name" name="middle_name"><br><br>
        <label>Last Name:</label><br>
        <input type="text" id="last_name" name="last_name" required><br><br>
        
        <label>Street Address:</label><br>
        <input type="text" id="sender_address" name="sender_address" required><br><br>
        <label>City:</label><br>
        <input type="text" id="sender_city" name="sender_city" required><br><br>
        <label>State:</label><br>
        <select name="sender_state" required style="padding: 5px;">
            <option value="CA" selected>CA</option>
            <option value="AL">AL</option><option value="AK">AK</option><option value="AZ">AZ</option><option value="AR">AR</option>
            <option value="CO">CO</option><option value="CT">CT</option><option value="DE">DE</option><option value="FL">FL</option>
            <option value="GA">GA</option><option value="HI">HI</option><option value="ID">ID</option><option value="IL">IL</option>
            <option value="IN">IN</option><option value="IA">IA</option><option value="KS">KS</option><option value="KY">KY</option>
            <option value="LA">LA</option><option value="ME">ME</option><option value="MD">MD</option><option value="MA">MA</option>
            <option value="MI">MI</option><option value="MN">MN</option><option value="MS">MS</option><option value="MO">MO</option>
            <option value="MT">MT</option><option value="NE">NE</option><option value="NV">NV</option><option value="NH">NH</option>
            <option value="NJ">NJ</option><option value="NM">NM</option><option value="NY">NY</option><option value="NC">NC</option>
            <option value="ND">ND</option><option value="OH">OH</option><option value="OK">OK</option><option value="OR">OR</option>
            <option value="PA">PA</option><option value="RI">RI</option><option value="SC">SC</option><option value="SD">SD</option>
            <option value="TN">TN</option><option value="TX">TX</option><option value="UT">UT</option><option value="VT">VT</option>
            <option value="VA">VA</option><option value="WA">WA</option><option value="WV">WV</option><option value="WI">WI</option>
            <option value="WY">WY</option>
        </select><br><br>
        <label>Zip:</label><br>
        <input type="text" id="sender_zip" name="sender_zip" required><br><br>
        <label>Email:</label><br>
        <input type="email" id="sender_email" name="sender_email" required><br><br>
        <label>Phone:</label><br>
        <input type="text" id="sender_phone" name="sender_phone" required><br><br>

        <h3>2. Debt Collector Information</h3>
        <label>Collector Name:</label><br>
        <input type="text" id="collector_name" name="collector_name" required><br><br>
        <label>Collector Attn / Title:</label><br>
        <input type="text" id="collector_title" name="collector_title" required><br><br>
        <label>Collector Street Address:</label><br>
        <input type="text" id="collector_address" name="collector_address" required><br><br>
        <label>Collector City, State, Zip:</label><br>
        <input type="text" id="collector_city_state_zip" name="collector_city_state_zip" required><br><br>

        <h3>2b. Second Collector / Law Firm (Optional)</h3>
        <label>Second Collector Name:</label><br>
        <input type="text" id="collector_name_2" name="collector_name_2"><br><br>
        <label>Second Collector Attn / Title:</label><br>
        <input type="text" id="collector_title_2" name="collector_title_2"><br><br>
        <label>Second Collector Street Address:</label><br>
        <input type="text" id="collector_address_2" name="collector_address_2"><br><br>
        <label>Second Collector City, State, Zip:</label><br>
        <input type="text" id="collector_city_state_zip_2" name="collector_city_state_zip_2"><br><br>

        <h3>2c. State Attorney General CC Info</h3>
        <label>State:</label><br>
        <select id="ag_state" name="ag_state" onchange="updateAG()" required style="padding: 5px; width: 100%;">
            <option value="ALABAMA">ALABAMA</option><option value="ALASKA">ALASKA</option><option value="ARIZONA">ARIZONA</option><option value="ARKANSAS">ARKANSAS</option><option value="CALIFORNIA" selected>CALIFORNIA</option><option value="COLORADO">COLORADO</option><option value="CONNECTICUT">CONNECTICUT</option><option value="DELAWARE">DELAWARE</option><option value="FLORIDA">FLORIDA</option><option value="GEORGIA">GEORGIA</option><option value="HAWAII">HAWAII</option><option value="IDAHO">IDAHO</option><option value="ILLINOIS">ILLINOIS</option><option value="INDIANA">INDIANA</option><option value="IOWA">IOWA</option><option value="KANSAS">KANSAS</option><option value="KENTUCKY">KENTUCKY</option><option value="LOUISIANA">LOUISIANA</option><option value="MAINE">MAINE</option><option value="MARYLAND">MARYLAND</option><option value="MASSACHUSETTS">MASSACHUSETTS</option><option value="MICHIGAN">MICHIGAN</option><option value="MINNESOTA">MINNESOTA</option><option value="MISSISSIPPI">MISSISSIPPI</option><option value="MISSOURI">MISSOURI</option><option value="MONTANA">MONTANA</option><option value="NEBRASKA">NEBRASKA</option><option value="NEVADA">NEVADA</option><option value="NEW HAMPSHIRE">NEW HAMPSHIRE</option><option value="NEW JERSEY">NEW JERSEY</option><option value="NEW MEXICO">NEW MEXICO</option><option value="NEW YORK">NEW YORK</option><option value="NORTH CAROLINA">NORTH CAROLINA</option><option value="NORTH DAKOTA">NORTH DAKOTA</option><option value="OHIO">OHIO</option><option value="OKLAHOMA">OKLAHOMA</option><option value="OREGON">OREGON</option><option value="PENNSYLVANIA">PENNSYLVANIA</option><option value="RHODE ISLAND">RHODE ISLAND</option><option value="SOUTH CAROLINA">SOUTH CAROLINA</option><option value="SOUTH DAKOTA">SOUTH DAKOTA</option><option value="TENNESSEE">TENNESSEE</option><option value="TEXAS">TEXAS</option><option value="UTAH">UTAH</option><option value="VERMONT">VERMONT</option><option value="VIRGINIA">VIRGINIA</option><option value="WASHINGTON">WASHINGTON</option><option value="WEST VIRGINIA">WEST VIRGINIA</option><option value="WISCONSIN">WISCONSIN</option><option value="WYOMING">WYOMING</option>
        </select><br><br>
        
        <label>AG Attn Lines:</label><br>
        <input type="text" id="ag_attn" name="ag_attn"><br><br>
        <label>AG Address:</label><br>
        <input type="text" id="ag_address" name="ag_address" required><br><br>

        <h3>3. Account Details</h3>
        <label>Original Creditor:</label><br>
        <input type="text" name="original_creditor" value="Citibank, N.A." required><br><br>
        <label>Notice Type (FIRST, SECOND, THIRD):</label><br>
        <input type="text" name="notice_type" value="FIRST" required><br><br>
        <label>Ordinal (1st, 2nd, 3rd):</label><br>
        <input type="text" name="notice_ordinal" value="1st" required><br><br>
        <label>Prior Date 1:</label><br>
        <input type="text" id="prior_date_1" name="prior_date_1" required><br><br>
        <label>Prior Date 2:</label><br>
        <input type="text" id="prior_date_2" name="prior_date_2" required><br><br>
        <label>DOB:</label><br>
        <input type="text" id="dob" name="dob" required><br><br>
        <label>SSN Last 4:</label><br>
        <input type="text" id="ssn_last4" name="ssn_last4" required><br><br>
        <label>Account Ending:</label><br>
        <input type="text" id="account_ending" name="account_ending" required><br><br>
        <label>Balance:</label><br>
        <input type="text" id="balance" name="balance" required><br><br>
        <label>Collector ID:</label><br>
        <input type="text" id="resurgent_id" name="resurgent_id" required><br><br>

        <h3>4. Lien & Exhibit Information</h3>
        <label>Do you have a filed $9 Billion UCC Lien?</label><br>
        <select name="has_lien" style="padding: 5px;">
            <option value="yes">Yes</option>
            <option value="no">No</option>
        </select><br><br>
        
        <label>Exhibit Number (Required if you have a lien):</label><br>
        <input type="text" name="exhibit"><br><br>

        <button type="submit" style="padding: 10px 20px; font-size: 16px; background-color: #007BFF; color: white; border: none; cursor: pointer;">Generate PDF</button>
    </form>
    
    <script>
        updateAG();
    </script>
</body>
</html>
"""

@app.route('/')
def index():
    import json
    return render_template_string(FORM_HTML, ag_data_json=json.dumps(AG_DATA))

@app.route('/generate', methods=['POST'])
def generate():
    state_abbr = request.form['sender_state']
    state_full = STATES.get(state_abbr, state_abbr)

    col_1 = request.form['collector_name']
    col_2 = request.form.get('collector_name_2', '').strip()
    
    if col_2:
        collector_full = f"{col_1} and/or {col_2}"
        has_second_collector = True
    else:
        collector_full = col_1
        has_second_collector = False

    first = request.form['first_name'].strip().title()
    middle = request.form.get('middle_name', '').strip().title()
    last = request.form['last_name'].strip().title()
    
    if middle:
        name_1 = f"{last.upper()}, {first.upper()} {middle.upper()}"
        name_2 = f"{first} {middle} {last}"
        name_3 = f"{first.upper()} {middle.upper()} {last.upper()}"
        name_4 = f"{last}, {first} {middle}"
    else:
        name_1 = f"{last.upper()}, {first.upper()}"
        name_2 = f"{first} {last}"
        name_3 = f"{first.upper()} {last.upper()}"
        name_4 = f"{last}, {first}"

    has_lien = request.form.get('has_lien') == 'yes'

    safe_collector = re.sub(r'[^a-zA-Z0-9_]', '', col_1.replace(' ', '_'))
    safe_ordinal = re.sub(r'[^a-zA-Z0-9_]', '', request.form['notice_ordinal'])
    doc_title = f"Jurisdiction_Validity_Request_{safe_collector}_{safe_ordinal}"

    data = {
        'date_generated': datetime.datetime.now().strftime("%B %d, %Y"),
        'sender_address': request.form['sender_address'],
        'sender_city': request.form['sender_city'],
        'sender_state_abbr': state_abbr,
        'sender_state_full': state_full,
        'sender_zip': request.form['sender_zip'],
        'sender_email': request.form['sender_email'],
        'sender_phone': request.form['sender_phone'],
        
        'collector_name': collector_full,
        'collector_name_1': col_1,
        'collector_name_2': col_2,
        'collector_title': request.form['collector_title'],
        'collector_address': request.form['collector_address'],
        'collector_city_state_zip': request.form['collector_city_state_zip'],
        'has_second_collector': has_second_collector,
        'collector_title_2': request.form.get('collector_title_2', ''),
        'collector_address_2': request.form.get('collector_address_2', ''),
        'collector_city_state_zip_2': request.form.get('collector_city_state_zip_2', ''),
        
        'ag_state': request.form['ag_state'].upper(),
        'ag_attn': request.form['ag_attn'].upper(),
        'ag_address': request.form['ag_address'].upper(),

        'name_1': name_1,
        'name_2': name_2,
        'name_3': name_3,
        'name_4': name_4,
        
        'original_creditor': request.form['original_creditor'],
        'notice_type': request.form['notice_type'].upper(),
        'notice_ordinal': request.form['notice_ordinal'],
        'prior_date_1': request.form['prior_date_1'],
        'prior_date_2': request.form['prior_date_2'],
        'dob': request.form['dob'],
        'ssn_last4': request.form['ssn_last4'],
        'account_ending': request.form['account_ending'],
        'balance': request.form['balance'],
        'resurgent_id': request.form['resurgent_id'],
        'exhibit': request.form.get('exhibit', ''),
        'has_lien': has_lien,
        'doc_title': doc_title
    }

    with open('template.html', 'r', encoding='utf-8') as f:
        template_content = f.read()
    
    rendered_html = render_template_string(template_content, **data)
    pdf_bytes = HTML(string=rendered_html, base_url=os.getcwd()).write_pdf()

    response = make_response(pdf_bytes)
    response.headers['Content-Type'] = 'application/pdf'
    response.headers['Content-Disposition'] = f'inline; filename={doc_title}.pdf'
    
    return response

if __name__ == '__main__':
    app.run(debug=True, port=5000)