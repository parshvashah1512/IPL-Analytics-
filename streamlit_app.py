import json
import re
from pathlib import Path

import pandas as pd
import streamlit as st

# Player styles are joined by Cricsheet registry ID; missing or ambiguous identities stay unclassified.
PLAYER_CLASSIFICATIONS = {'A Ashish Reddy': ('Right-handed', 'Pace'),
 'A Badoni': ('Right-handed', 'Spin'),
 'A Chandila': ('Right-handed', 'Spin'),
 'A Chopra': ('Right-handed', 'Mixed'),
 'A Choudhary': ('Right-handed', 'Pace'),
 'A Dananjaya': ('Left-handed', 'Spin'),
 'A Flintoff': ('Right-handed', 'Pace'),
 'A Kamboj': ('Right-handed', 'Pace'),
 'A Kripal Singh': ('Right-handed', 'Pace'),
 'A Kumble': ('Right-handed', 'Spin'),
 'A Manohar': ('Right-handed', 'Spin'),
 'A Mishra': ('Right-handed', 'Spin'),
 'A Mithun': ('Right-handed', 'Pace'),
 'A Mukund': ('Left-handed', 'Spin'),
 'A Nand Kishore': ('Right-handed', 'Pace'),
 'A Nehra': ('Right-handed', 'Pace'),
 'A Nel': ('Right-handed', 'Pace'),
 'A Nortje': ('Right-handed', 'Pace'),
 'A Raghuvanshi': ('Right-handed', 'Spin'),
 'A Singh': ('Right-handed', 'Pace'),
 'A Symonds': ('Right-handed', 'Mixed'),
 'A Tomar': ('Right-handed', 'Spin'),
 'A Uniyal': ('Left-handed', 'Pace'),
 'A Zampa': ('Right-handed', 'Spin'),
 'AA Bilakhia': ('Right-handed', 'Pace'),
 'AA Chavan': ('Left-handed', 'Spin'),
 'AA Jhunjhunwala': ('Right-handed', 'Spin'),
 'AA Kazi': ('Left-handed', 'Spin'),
 'AA Kulkarni': ('Right-handed', 'Pace'),
 'AA Noffke': ('Right-handed', 'Pace'),
 'AB Agarkar': ('Right-handed', 'Pace'),
 'AB Barath': ('Right-handed', 'Spin'),
 'AB Dinda': ('Right-handed', 'Pace'),
 'AB McDonald': ('Right-handed', 'Pace'),
 'AB de Villiers': ('Right-handed', 'Pace'),
 'AC Blizzard': ('Left-handed', 'Pace'),
 'AC Gilchrist': ('Left-handed', 'Spin'),
 'AC Thomas': ('Right-handed', 'Pace'),
 'AC Voges': ('Right-handed', 'Spin'),
 'AD Hales': ('Right-handed', 'Pace'),
 'AD Mascarenhas': ('Right-handed', 'Pace'),
 'AD Mathews': ('Right-handed', 'Pace'),
 'AD Nath': ('Right-handed', 'Pace'),
 'AD Russell': ('Right-handed', 'Pace'),
 'AF Milne': ('Right-handed', 'Pace'),
 'AG Murtaza': ('Left-handed', 'Spin'),
 'AG Paunikar': ('Right-handed', None),
 'AG Wharf': ('Right-handed', 'Pace'),
 'AJ Finch': ('Right-handed', 'Spin'),
 'AJ Hosein': ('Left-handed', 'Spin'),
 'AJ Pycroft': ('Right-handed', 'Spin'),
 'AJ Turner': ('Right-handed', 'Spin'),
 'AJ Tye': ('Right-handed', 'Pace'),
 'AK Argal': ('Right-handed', 'Pace'),
 'AK Markram': ('Right-handed', 'Spin'),
 'AK Mitra': ('Right-handed', 'Spin'),
 'AL Menaria': ('Left-handed', 'Spin'),
 'AM Ghazanfar': ('Right-handed', 'Spin'),
 'AM Nayar': ('Left-handed', 'Pace'),
 'AM Rahane': ('Right-handed', 'Pace'),
 'AM Saheba': ('Right-handed', None),
 'AM Salvi': ('Right-handed', 'Pace'),
 'AN Ahmed': ('Right-handed', 'Pace'),
 'AN Ghosh': ('Right-handed', 'Pace'),
 'AP Dole': ('Right-handed', 'Pace'),
 'AP Majumdar': ('Right-handed', 'Spin'),
 'AP Tare': ('Right-handed', None),
 'AR Bawne': ('Right-handed', 'Spin'),
 'AR Patel': ('Left-handed', 'Spin'),
 'AS Joseph': ('Right-handed', 'Pace'),
 'AS Pathania': ('Right-handed', 'Pace'),
 'AS Rajpoot': ('Right-handed', 'Pace'),
 'AS Raut': ('Right-handed', 'Spin'),
 'AS Roy': ('Left-handed', 'Spin'),
 'AS Yadav': ('Right-handed', 'Spin'),
 'AT Carey': ('Left-handed', None),
 'AT Holdstock': ('Right-handed', 'Pace'),
 'AT Rayudu': ('Right-handed', 'Spin'),
 'AU Rashid': ('Right-handed', 'Spin'),
 'AUK Pathan': ('Right-handed', 'Pace'),
 'AV Wankhade': ('Right-handed', 'Pace'),
 'Abdul Basith': ('Right-handed', 'Spin'),
 'Abdul Samad': ('Right-handed', 'Spin'),
 'Abdur Razzak': ('Left-handed', 'Spin'),
 'Abhishek Sharma': ('Left-handed', 'Spin'),
 'Abishek Porel': ('Left-handed', None),
 'Akash Deep': ('Right-handed', 'Pace'),
 'Akash Madhwal': ('Right-handed', 'Pace'),
 'Akash Singh': ('Right-handed', 'Pace'),
 'Akshat Raghuwanshi': ('Right-handed', 'Spin'),
 'Aleem Dar': ('Right-handed', 'Spin'),
 'Aman Hakim Khan': ('Right-handed', 'Pace'),
 'Amit Sharma': ('Right-handed', 'Spin'),
 'Anand Rajan': ('Right-handed', 'Pace'),
 'Aniket Verma': ('Right-handed', 'Pace'),
 'Anirudh Singh': ('Left-handed', 'Pace'),
 'Ankit Sharma': ('Left-handed', 'Spin'),
 'Ankit Soni': ('Right-handed', 'Spin'),
 'Anmolpreet Singh': ('Right-handed', 'Spin'),
 'Anuj Rawat': ('Left-handed', None),
 'Anureet Singh': ('Right-handed', 'Pace'),
 'Arjun Tendulkar': ('Left-handed', 'Pace'),
 'Arshad Khan': ('Left-handed', 'Pace'),
 'Arshad Khan (2)': ('Left-handed', 'Pace'),
 'Arshdeep Singh': ('Left-handed', 'Pace'),
 'Asad Rauf': ('Right-handed', 'Spin'),
 'Ashutosh Sharma': ('Right-handed', None),
 'Ashwani Kumar': ('Left-handed', 'Pace'),
 'Atharva Taide': ('Left-handed', 'Spin'),
 'Auqib Nabi': ('Right-handed', 'Pace'),
 'Avesh Khan': ('Right-handed', 'Pace'),
 'Azhar Mahmood': ('Right-handed', 'Pace'),
 'Azmatullah Omarzai': ('Right-handed', 'Pace'),
 'B Akhil': ('Right-handed', 'Pace'),
 'B Aparajith': ('Right-handed', 'Spin'),
 'B Chipli': ('Right-handed', 'Pace'),
 'B Geeves': ('Right-handed', 'Pace'),
 'B Indrajith': ('Right-handed', 'Spin'),
 'B Kumar': ('Right-handed', 'Pace'),
 'B Laughlin': ('Right-handed', 'Pace'),
 'B Lee': ('Right-handed', 'Pace'),
 'B Muzarabani': ('Right-handed', 'Pace'),
 'B Sai Sudharsan': ('Left-handed', 'Spin'),
 'B Stanlake': ('Left-handed', 'Pace'),
 'B Sumanth': ('Right-handed', 'Pace'),
 'B Vij': ('Right-handed', 'Spin'),
 'BA Bhatt': ('Left-handed', 'Spin'),
 'BA Stokes': ('Left-handed', 'Pace'),
 'BAW Mendis': ('Right-handed', 'Spin'),
 'BB McCullum': ('Right-handed', 'Mixed'),
 'BB Samantray': ('Right-handed', 'Pace'),
 'BB Sran': ('Left-handed', 'Pace'),
 'BCJ Cutting': ('Right-handed', 'Pace'),
 'BE Hendricks': ('Left-handed', 'Pace'),
 'BJ Dwarshuis': ('Left-handed', 'Pace'),
 'BJ Haddin': ('Right-handed', None),
 'BJ Hodge': ('Right-handed', 'Spin'),
 'BJ Rohrer': ('Left-handed', None),
 'BK Ravi': ('Right-handed', 'Pace'),
 'BKG Mendis': ('Right-handed', 'Spin'),
 'BMAJ Mendis': ('Left-handed', 'Spin'),
 'BNJ Oxenford': ('Right-handed', 'Spin'),
 'BR Doctrove': ('Right-handed', None),
 'BR Dunk': ('Left-handed', 'Spin'),
 'BR Sharath': ('Right-handed', None),
 'BW Hilfenhaus': ('Right-handed', 'Pace'),
 'Basil Thampi': ('Right-handed', 'Pace'),
 'Bipul Sharma': ('Left-handed', 'Spin'),
 'C Bosch': ('Right-handed', 'Pace'),
 'C Connolly': ('Left-handed', 'Spin'),
 'C Ganapathy': ('Right-handed', 'Pace'),
 'C Green': ('Right-handed', 'Pace'),
 'C Madan': ('Right-handed', None),
 'C Munro': ('Left-handed', 'Pace'),
 'C Nanda': ('Right-handed', 'Spin'),
 'C Sakariya': ('Left-handed', 'Pace'),
 'C de Grandhomme': ('Right-handed', 'Pace'),
 'CA Ingram': ('Left-handed', 'Spin'),
 'CA Lynn': ('Right-handed', 'Spin'),
 'CA Pujara': ('Right-handed', 'Spin'),
 'CB Gaffaney': ('Right-handed', None),
 'CH Gayle': ('Left-handed', 'Spin'),
 'CH Lloyd': ('Left-handed', 'Pace'),
 'CH Morris': ('Right-handed', 'Pace'),
 'CJ Anderson': ('Left-handed', 'Pace'),
 'CJ Dala': ('Right-handed', 'Pace'),
 'CJ Ferguson': ('Right-handed', 'Pace'),
 'CJ Green': ('Right-handed', 'Spin'),
 'CJ Jordan': ('Right-handed', 'Pace'),
 'CJ McKay': ('Right-handed', 'Pace'),
 'CK Kapugedera': ('Right-handed', 'Pace'),
 'CK Langeveldt': ('Right-handed', 'Pace'),
 'CL White': ('Right-handed', 'Spin'),
 'CM Gautam': ('Right-handed', None),
 'CR Brathwaite': ('Right-handed', 'Pace'),
 'CR Woakes': ('Right-handed', 'Pace'),
 'CRD Fernando': ('Right-handed', 'Pace'),
 'CV Varun': ('Right-handed', 'Spin'),
 'Chinmay Sharma': ('Right-handed', 'Pace'),
 'D Brevis': ('Right-handed', 'Spin'),
 'D Ferreira': ('Right-handed', None),
 'D Govindjee': ('Left-handed', 'Spin'),
 'D Jansen': ('Right-handed', 'Pace'),
 'D Kalyankrishna': ('Right-handed', 'Pace'),
 'D Madushanka': ('Right-handed', 'Pace'),
 'D Padikkal': ('Left-handed', 'Spin'),
 'D Pretorius': ('Right-handed', 'Pace'),
 'D Salunkhe': ('Right-handed', 'Spin'),
 'D Wiese': ('Right-handed', 'Pace'),
 'D du Preez': ('Right-handed', 'Pace'),
 'DA Miller': ('Left-handed', 'Spin'),
 'DA Payne': ('Right-handed', 'Pace'),
 'DA Warner': ('Left-handed', 'Spin'),
 'DAJ Bracewell': ('Right-handed', 'Pace'),
 'DB Das': ('Right-handed', 'Spin'),
 'DB Ravi Teja': ('Right-handed', 'Spin'),
 'DC Boon': ('Right-handed', 'Spin'),
 'DE Bollinger': ('Left-handed', 'Pace'),
 'DG Nalkande': ('Right-handed', 'Pace'),
 'DH Yagnik': ('Left-handed', None),
 'DJ Bravo': ('Right-handed', 'Pace'),
 'DJ Harper': ('Right-handed', None),
 'DJ Harris': ('Right-handed', 'Pace'),
 'DJ Hooda': ('Right-handed', 'Spin'),
 'DJ Hussey': ('Right-handed', 'Spin'),
 'DJ Jacobs': ('Right-handed', 'Pace'),
 'DJ Malan': ('Left-handed', 'Spin'),
 'DJ Mitchell': ('Right-handed', 'Pace'),
 'DJ Muthuswami': ('Right-handed', 'Pace'),
 'DJ Thornely': ('Right-handed', 'Mixed'),
 'DJ Willey': ('Left-handed', 'Pace'),
 'DJG Sammy': ('Right-handed', 'Pace'),
 'DJM Short': ('Left-handed', 'Spin'),
 'DL Chahar': ('Right-handed', 'Pace'),
 'DL Vettori': ('Left-handed', 'Spin'),
 'DM Bravo': ('Left-handed', 'Pace'),
 'DNT Zoysa': ('Left-handed', 'Pace'),
 'DP Conway': ('Left-handed', 'Pace'),
 'DP Nannes': ('Right-handed', 'Pace'),
 'DP Vijaykumar': ('Right-handed', 'Pace'),
 'DPMD Jayawardene': ('Right-handed', 'Pace'),
 'DR Martyn': ('Right-handed', 'Pace'),
 'DR Sams': ('Right-handed', 'Pace'),
 'DR Shorey': ('Right-handed', 'Spin'),
 'DR Smith': ('Right-handed', 'Pace'),
 'DS Kulkarni': ('Right-handed', 'Pace'),
 'DS Lehmann': ('Left-handed', 'Spin'),
 'DS Manohar': ('Left-handed', 'Pace'),
 'DT Christian': ('Right-handed', 'Pace'),
 'DT Patil': ('Right-handed', None),
 'DW Steyn': ('Right-handed', 'Pace'),
 'Dhruv Jurel': ('Right-handed', None),
 'E Lewis': ('Left-handed', None),
 'E Malinga': ('Left-handed', 'Pace'),
 'EJG Morgan': ('Left-handed', 'Pace'),
 'ER Dwivedi': ('Right-handed', None),
 'F Behardien': ('Right-handed', 'Pace'),
 'F du Plessis': ('Right-handed', 'Spin'),
 'FA Allen': ('Right-handed', 'Spin'),
 'FH Allen': ('Right-handed', None),
 'FH Edwards': ('Right-handed', 'Pace'),
 'FM Engineer': ('Right-handed', 'Spin'),
 'FY Fazal': ('Left-handed', 'Pace'),
 'Fazalhaq Farooqi': ('Right-handed', 'Pace'),
 'G Coetzee': ('Right-handed', 'Pace'),
 'G Gambhir': ('Left-handed', 'Spin'),
 'GA Pratapkumar': ('Right-handed', 'Spin'),
 'GB Hogg': ('Left-handed', 'Spin'),
 'GC Smith': ('Left-handed', 'Spin'),
 'GC Viljoen': ('Right-handed', 'Pace'),
 'GD McGrath': ('Right-handed', 'Pace'),
 'GD Phillips': ('Right-handed', 'Spin'),
 'GF Labrooy': ('Right-handed', 'Pace'),
 'GF Linde': ('Left-handed', 'Spin'),
 'GH Vihari': ('Right-handed', 'Spin'),
 'GHS Garton': ('Left-handed', 'Pace'),
 'GJ Bailey': ('Right-handed', 'Pace'),
 'GJ Maxwell': ('Right-handed', 'Spin'),
 'GR Napier': ('Right-handed', 'Pace'),
 'GR Sadashiv Iyer': ('Right-handed', None),
 'GR Viswanath': ('Right-handed', 'Spin'),
 'GS Sandhu': ('Left-handed', 'Pace'),
 'Gagandeep Singh': ('Right-handed', 'Pace'),
 'Gulbadin Naib': ('Right-handed', 'Pace'),
 'Gurkeerat Singh': ('Right-handed', 'Spin'),
 'Gurnoor Brar': ('Left-handed', 'Pace'),
 'H Das': ('Right-handed', None),
 'H Klaasen': ('Right-handed', 'Spin'),
 'H Sharma': ('Right-handed', 'Spin'),
 'HAS Khalid': ('Right-handed', 'Spin'),
 'HC Brook': ('Right-handed', 'Pace'),
 'HDPK Dharmasena': ('Right-handed', 'Spin'),
 'HE van der Dussen': ('Right-handed', 'Spin'),
 'HF Gurney': ('Right-handed', 'Pace'),
 'HH Gibbs': ('Right-handed', None),
 'HH Pandya': ('Right-handed', 'Pace'),
 'HM Amla': ('Right-handed', 'Mixed'),
 'HR Shokeen': ('Right-handed', 'Spin'),
 'HS Sekhon': ('Right-handed', 'Spin'),
 'HV Patel': ('Right-handed', 'Pace'),
 'Harbhajan Singh': ('Right-handed', 'Spin'),
 'Harpreet Brar': ('Left-handed', 'Spin'),
 'Harpreet Singh': ('Left-handed', 'Pace'),
 'Harsh Dubey': ('Left-handed', 'Spin'),
 'Harshit Rana': ('Right-handed', 'Pace'),
 'Himmat Singh': ('Right-handed', 'Spin'),
 'I Malhotra': ('Right-handed', 'Pace'),
 'I Sharma': ('Right-handed', 'Pace'),
 'I Udana': ('Right-handed', 'Pace'),
 'IC Pandey': ('Right-handed', 'Pace'),
 'IC Porel': ('Right-handed', 'Pace'),
 'IJ Gould': ('Left-handed', None),
 'IK Pathan': ('Left-handed', 'Pace'),
 'IL Howell': ('Left-handed', 'Pace'),
 'IR Jaggi': ('Right-handed', 'Spin'),
 'IR Siddiqui': ('Right-handed', 'Pace'),
 'IS Sodhi': ('Right-handed', 'Spin'),
 'Imran Tahir': ('Right-handed', 'Spin'),
 'Iqbal Abdulla': ('Left-handed', 'Spin'),
 'Ishan Kishan': ('Left-handed', None),
 'J Arunkumar': ('Right-handed', 'Spin'),
 'J Botha': ('Right-handed', 'Spin'),
 'J Fraser-McGurk': ('Right-handed', 'Spin'),
 'J Little': ('Right-handed', 'Pace'),
 'J Madanagopal': ('Right-handed', 'Spin'),
 'J Overton': ('Right-handed', 'Pace'),
 'J Srinath': ('Right-handed', 'Pace'),
 'J Suchith': ('Left-handed', 'Spin'),
 'J Syed Mohammad': ('Left-handed', 'Spin'),
 'J Theron': ('Right-handed', 'Pace'),
 'J Yadav': ('Right-handed', 'Spin'),
 'JA Duffy': ('Right-handed', 'Pace'),
 'JA Morkel': ('Left-handed', 'Pace'),
 'JA Richardson': ('Right-handed', 'Pace'),
 'JC Archer': ('Right-handed', 'Pace'),
 'JC Buttler': ('Right-handed', None),
 'JD Ryder': ('Left-handed', 'Pace'),
 'JD Unadkat': ('Right-handed', 'Pace'),
 'JDP Oram': ('Left-handed', 'Pace'),
 'JDS Neesham': ('Left-handed', 'Pace'),
 'JE Root': ('Right-handed', 'Spin'),
 'JE Taylor': ('Right-handed', 'Pace'),
 'JEC Franklin': ('Left-handed', 'Pace'),
 'JG Bethell': ('Left-handed', 'Spin'),
 'JH Kallis': ('Right-handed', 'Pace'),
 'JJ Bumrah': ('Right-handed', 'Pace'),
 'JJ Roy': ('Right-handed', None),
 'JJ van der Wath': ('Right-handed', 'Pace'),
 'JL Denly': ('Right-handed', 'Spin'),
 'JL Pattinson': ('Left-handed', 'Pace'),
 'JM Bairstow': ('Right-handed', 'Pace'),
 'JM Cox': ('Right-handed', None),
 'JM Kemp': ('Right-handed', 'Pace'),
 'JM Sharma': ('Right-handed', None),
 'JO Holder': ('Right-handed', 'Pace'),
 'JP Behrendorff': ('Right-handed', 'Pace'),
 'JP Duminy': ('Left-handed', 'Spin'),
 'JP Faulkner': ('Right-handed', 'Pace'),
 'JP Inglis': ('Right-handed', None),
 'JPR Scantlebury-Searles': ('Right-handed', 'Pace'),
 'JR Hazlewood': ('Left-handed', 'Pace'),
 'JR Hopes': ('Right-handed', 'Pace'),
 'JR Philippe': ('Right-handed', None),
 'JW Hastings': ('Right-handed', 'Pace'),
 'Jalaj S Saxena': ('Right-handed', 'Spin'),
 'Jasbir Singh': ('Right-handed', 'Spin'),
 'Jaskaran Singh': ('Right-handed', 'Pace'),
 'Joginder Sharma': ('Right-handed', 'Pace'),
 'K Bharatan': ('Right-handed', 'Spin'),
 'K Goel': ('Left-handed', 'Spin'),
 'K Gowtham': ('Right-handed', 'Spin'),
 'K Kartikeya': ('Right-handed', 'Spin'),
 'K Khejroliya': ('Left-handed', 'Pace'),
 'K Rabada': ('Left-handed', 'Pace'),
 'K Santokie': ('Left-handed', 'Pace'),
 'K Sharma': ('Right-handed', 'Spin'),
 'K Srinath': ('Right-handed', 'Spin'),
 'K Srinivasan': ('Right-handed', 'Spin'),
 'K Upadhyay': ('Right-handed', 'Pace'),
 'K Yadav': ('Left-handed', 'Pace'),
 'KA Jamieson': ('Right-handed', 'Pace'),
 'KA Maharaj': ('Right-handed', 'Spin'),
 'KA Pollard': ('Right-handed', 'Pace'),
 'KAJ Roach': ('Right-handed', 'Pace'),
 'KB Arun Karthik': ('Right-handed', 'Spin'),
 'KC Cariappa': ('Right-handed', 'Spin'),
 'KC Sangakkara': ('Left-handed', 'Spin'),
 'KD Karthik': ('Right-handed', 'Spin'),
 'KH Devdhar': ('Right-handed', None),
 'KH Pandya': ('Left-handed', 'Spin'),
 'KJ Abbott': ('Right-handed', 'Pace'),
 'KK Ahmed': ('Right-handed', 'Pace'),
 'KK Cooper': ('Right-handed', 'Pace'),
 'KK Nair': ('Right-handed', 'Spin'),
 'KL Nagarkoti': ('Right-handed', 'Pace'),
 'KL Rahul': ('Right-handed', None),
 'KM Asif': ('Right-handed', 'Pace'),
 'KM Gandhi': ('Right-handed', 'Spin'),
 'KM Jadhav': ('Right-handed', 'Spin'),
 'KMA Paul': ('Right-handed', 'Pace'),
 'KMDN Kulasekara': ('Right-handed', 'Pace'),
 'KN Ananthapadmanabhan': ('Right-handed', 'Spin'),
 'KP Appanna': ('Right-handed', 'Spin'),
 'KP Pietersen': ('Right-handed', 'Spin'),
 'KR Mayers': ('Left-handed', 'Pace'),
 'KR Sen': ('Right-handed', 'Pace'),
 'KS Bharat': ('Right-handed', None),
 'KS Rathore': ('Left-handed', None),
 'KS Sharma': ('Right-handed', 'Spin'),
 'KS Williamson': ('Right-handed', 'Spin'),
 'KT Maphaka': ('Left-handed', 'Pace'),
 'KV Sharma': ('Left-handed', 'Spin'),
 'KW Richardson': ('Right-handed', 'Pace'),
 'Kamran Akmal': ('Right-handed', None),
 'Kamran Khan': ('Left-handed', 'Pace'),
 'Karanveer Singh': ('Right-handed', 'Spin'),
 'Karim Janat': ('Right-handed', 'Pace'),
 'Kartik Tyagi': ('Right-handed', 'Pace'),
 'Kuldeep Yadav': ('Left-handed', 'Spin'),
 'Kumar Kushagra': ('Right-handed', None),
 'L Ablish': ('Right-handed', 'Pace'),
 'L Balaji': ('Right-handed', 'Pace'),
 'L Ngidi': ('Right-handed', 'Pace'),
 'L Ronchi': ('Right-handed', None),
 'L Wood': ('Left-handed', 'Pace'),
 'LA Carseldine': ('Left-handed', 'Pace'),
 'LA Pomersbach': ('Left-handed', 'Spin'),
 'LB Williams': ('Left-handed', 'Pace'),
 'LE Plunkett': ('Right-handed', 'Pace'),
 'LG Pretorius': ('Left-handed', None),
 'LH Ferguson': ('Right-handed', 'Pace'),
 'LI Meriwala': ('Left-handed', 'Pace'),
 'LJ Wright': ('Right-handed', 'Pace'),
 'LMP Simmons': ('Right-handed', 'Pace'),
 'LPC Silva': ('Right-handed', 'Spin'),
 'LR Shukla': ('Right-handed', 'Pace'),
 'LRPL Taylor': ('Right-handed', 'Spin'),
 'LS Livingstone': ('Right-handed', 'Spin'),
 'Lalit Yadav': ('Right-handed', 'Spin'),
 'Liton Das': ('Right-handed', 'Spin'),
 'M Ashwin': ('Right-handed', 'Spin'),
 'M Erasmus': ('Right-handed', 'Pace'),
 'M Jansen': ('Right-handed', 'Pace'),
 'M Kaif': ('Right-handed', 'Spin'),
 'M Kartik': ('Left-handed', 'Spin'),
 'M Klinger': ('Right-handed', None),
 'M Manhas': ('Right-handed', 'Spin'),
 'M Markande': ('Right-handed', 'Spin'),
 'M Morkel': ('Left-handed', 'Pace'),
 'M Muralitharan': ('Right-handed', 'Spin'),
 'M Nayyar': ('Right-handed', 'Spin'),
 'M Ntini': ('Right-handed', 'Pace'),
 'M Pathirana': ('Right-handed', 'Pace'),
 'M Prasidh Krishna': ('Right-handed', 'Pace'),
 'M Rawat': ('Right-handed', None),
 'M Shahrukh Khan': ('Right-handed', 'Spin'),
 'M Siddharth': ('Right-handed', 'Spin'),
 'M Theekshana': ('Right-handed', 'Spin'),
 'M Vijay': ('Right-handed', 'Spin'),
 'M Vohra': ('Right-handed', 'Pace'),
 'M de Lange': ('Right-handed', 'Pace'),
 'MA Agarwal': ('Right-handed', 'Spin'),
 'MA Gough': ('Right-handed', 'Spin'),
 'MA Khote': ('Right-handed', 'Pace'),
 'MA Starc': ('Left-handed', 'Pace'),
 'MA Wood': ('Right-handed', 'Pace'),
 'MB Parmar': ('Right-handed', 'Spin'),
 'MC Henriques': ('Right-handed', 'Pace'),
 'MC Juneja': ('Right-handed', 'Spin'),
 'MD Mishra': ('Right-handed', 'Spin'),
 'MD Shanaka': ('Right-handed', 'Pace'),
 'MDKJ Perera': ('Left-handed', None),
 'MEK Hussey': ('Left-handed', 'Pace'),
 'MF Maharoof': ('Right-handed', 'Pace'),
 'MG Bracewell': ('Left-handed', 'Spin'),
 'MG Johnson': ('Left-handed', 'Pace'),
 'MG Neser': ('Right-handed', 'Pace'),
 'MJ Clarke': ('Right-handed', 'Spin'),
 'MJ Guptill': ('Right-handed', 'Spin'),
 'MJ Henry': ('Right-handed', 'Pace'),
 'MJ Lumb': ('Left-handed', 'Pace'),
 'MJ McClenaghan': ('Left-handed', 'Pace'),
 'MJ Owen': ('Right-handed', 'Pace'),
 'MJ Santner': ('Left-handed', 'Spin'),
 'MJ Suthar': ('Left-handed', 'Spin'),
 'MK Lomror': ('Left-handed', 'Spin'),
 'MK Pandey': ('Right-handed', 'Pace'),
 'MK Tiwary': ('Right-handed', 'Spin'),
 'ML Hayden': ('Left-handed', 'Pace'),
 'MM Ali': ('Left-handed', 'Spin'),
 'MM Patel': ('Right-handed', 'Pace'),
 'MM Sharma': ('Right-handed', 'Pace'),
 'MN Samuels': ('Right-handed', 'Spin'),
 'MN van Wyk': ('Right-handed', 'Spin'),
 'MP Breetzke': ('Right-handed', None),
 'MP Stoinis': ('Right-handed', 'Pace'),
 'MP Yadav': ('Right-handed', 'Pace'),
 'MR Benson': ('Left-handed', 'Spin'),
 'MR Marsh': ('Right-handed', 'Pace'),
 'MS Bhandage': ('Left-handed', 'Pace'),
 'MS Bisla': ('Right-handed', None),
 'MS Dhoni': ('Right-handed', 'Pace'),
 'MS Gony': ('Right-handed', 'Pace'),
 'MS Mahal': ('Right-handed', 'Spin'),
 'MS Wade': ('Left-handed', 'Pace'),
 'MV Boucher': ('Right-handed', 'Pace'),
 'MW Short': ('Right-handed', 'Spin'),
 'Mandeep Singh': ('Right-handed', 'Pace'),
 'Mashrafe Mortaza': ('Right-handed', 'Pace'),
 'Mayank Dagar': ('Right-handed', 'Spin'),
 'Mayank Rawat': ('Right-handed', 'Spin'),
 'Milind Kumar': ('Right-handed', 'Spin'),
 'Misbah-ul-Haq': ('Right-handed', 'Spin'),
 'Mohammad Ashraful': ('Right-handed', 'Spin'),
 'Mohammad Asif': ('Left-handed', 'Pace'),
 'Mohammad Hafeez': ('Right-handed', 'Spin'),
 'Mohammad Nabi': ('Right-handed', 'Spin'),
 'Mohammed Shami': ('Right-handed', 'Pace'),
 'Mohammed Siraj': ('Right-handed', 'Pace'),
 'Mohit Rathee': ('Right-handed', 'Spin'),
 'Mohsin Khan': ('Left-handed', 'Pace'),
 'Monu Kumar': ('Right-handed', 'Pace'),
 'Mujeeb Ur Rahman': ('Right-handed', 'Spin'),
 'Mukesh Choudhary': ('Left-handed', 'Pace'),
 'Mukesh Kumar': ('Right-handed', 'Pace'),
 'Mustafizur Rahman': ('Left-handed', 'Pace'),
 'N Burger': ('Left-handed', 'Pace'),
 'N Jagadeesan': ('Right-handed', None),
 'N Pooran': ('Left-handed', 'Spin'),
 'N Rana': ('Left-handed', 'Mixed'),
 'N Saini': ('Right-handed', None),
 'N Sindhu': ('Left-handed', 'Spin'),
 'N Thushara': ('Right-handed', 'Pace'),
 'N Wadhera': ('Left-handed', 'Spin'),
 'NA Patwardhan': ('Right-handed', None),
 'NA Saini': ('Right-handed', 'Pace'),
 'NB Singh': ('Right-handed', 'Pace'),
 'ND Doshi': ('Right-handed', 'Spin'),
 'NJ Llong': ('Left-handed', 'Spin'),
 'NJ Maddinson': ('Left-handed', 'Spin'),
 'NJ Rimmington': ('Right-handed', 'Pace'),
 'NK Patel': ('Left-handed', None),
 'NL McCullum': ('Right-handed', 'Spin'),
 'NLTC Perera': ('Left-handed', 'Pace'),
 'NM Coulter-Nile': ('Right-handed', 'Pace'),
 'NS Naik': ('Right-handed', None),
 'NT Ellis': ('Right-handed', 'Pace'),
 'NV Ojha': ('Right-handed', None),
 'Naman Dhir': ('Right-handed', 'Spin'),
 'Navdeep Saini': ('Right-handed', 'Pace'),
 'Navdeep Singh': ('Right-handed', 'Spin'),
 'Naveen-ul-Haq': ('Right-handed', 'Pace'),
 'Nithish Kumar Reddy': ('Right-handed', 'Pace'),
 'Nitin Menon': ('Right-handed', None),
 'Noor Ahmad': ('Right-handed', 'Spin'),
 'O Thomas': ('Left-handed', 'Pace'),
 'OA Shah': ('Right-handed', 'Spin'),
 'OC McCoy': ('Left-handed', 'Pace'),
 'OF Smith': ('Right-handed', 'Pace'),
 'P Amarnath': ('Right-handed', 'Pace'),
 'P Awana': ('Right-handed', 'Pace'),
 'P Chopra': ('Right-handed', 'Spin'),
 'P Dharmani': ('Right-handed', None),
 'P Dogra': ('Right-handed', 'Spin'),
 'P Dubey': ('Right-handed', 'Spin'),
 'P Kumar': ('Right-handed', 'Pace'),
 'P Negi': ('Left-handed', 'Spin'),
 'P Nissanka': ('Right-handed', None),
 'P Parameswaran': ('Right-handed', 'Pace'),
 'P Prasanth': ('Left-handed', 'Spin'),
 'P Ray Barman': ('Right-handed', 'Spin'),
 'P Sahu': ('Right-handed', 'Spin'),
 'P Simran Singh': ('Right-handed', None),
 'P Suyal': ('Right-handed', 'Pace'),
 'PA Patel': ('Left-handed', 'Spin'),
 'PA Reddy': ('Right-handed', 'Spin'),
 'PBB Rajapaksa': ('Left-handed', 'Pace'),
 'PC Valthaty': ('Right-handed', 'Pace'),
 'PD Collingwood': ('Right-handed', 'Pace'),
 'PD Salt': ('Right-handed', 'Spin'),
 'PH Solanki': ('Right-handed', 'Spin'),
 'PHKD Mendis': ('Left-handed', 'Spin'),
 'PJ Cummins': ('Right-handed', 'Pace'),
 'PJ Sangwan': ('Right-handed', 'Pace'),
 'PK Garg': ('Right-handed', 'Pace'),
 'PK Khakhar': ('Right-handed', 'Spin'),
 'PM Sarvesh Kumar': ('Right-handed', 'Pace'),
 'PN Mankad': ('Right-handed', 'Pace'),
 'PP Chawla': ('Left-handed', 'Spin'),
 'PP Ojha': ('Left-handed', 'Spin'),
 'PP Shaw': ('Right-handed', 'Spin'),
 'PR Reiffel': ('Right-handed', 'Pace'),
 'PR Shah': ('Right-handed', None),
 'PR Veer': ('Right-handed', 'Spin'),
 'PSP Handscomb': ('Right-handed', None),
 'PV Tambe': ('Right-handed', 'Spin'),
 'PVD Chameera': ('Right-handed', 'Pace'),
 'PWA Mulder': ('Right-handed', 'Pace'),
 'PWH de Silva': ('Right-handed', 'Spin'),
 'Pankaj Singh': ('Right-handed', 'Pace'),
 'Parvez Rasool': ('Right-handed', 'Spin'),
 'Prakash Bhatt': ('Right-handed', None),
 'Prince Yadav': ('Right-handed', 'Pace'),
 'Priyansh Arya': ('Left-handed', 'Spin'),
 'Q de Kock': ('Left-handed', None),
 'R Ashwin': ('Right-handed', 'Spin'),
 'R Bhatia': ('Right-handed', 'Pace'),
 'R Bishnoi': ('Right-handed', 'Pace'),
 'R Dhawan': ('Right-handed', 'Pace'),
 'R Dravid': ('Right-handed', 'Spin'),
 'R Goyal': ('Left-handed', 'Spin'),
 'R McLaren': ('Left-handed', 'Pace'),
 'R Ninan': ('Right-handed', 'Spin'),
 'R Parag': ('Right-handed', 'Spin'),
 'R Powell': ('Right-handed', 'Pace'),
 'R Rajesh Kannan': ('Right-handed', 'Spin'),
 'R Rampaul': ('Left-handed', 'Pace'),
 'R Ravindra': ('Left-handed', 'Spin'),
 'R Sai Kishore': ('Left-handed', 'Spin'),
 'R Sanjay Yadav': ('Left-handed', 'Spin'),
 'R Sathish': ('Right-handed', 'Pace'),
 'R Seth': ('Right-handed', 'Pace'),
 'R Sharma': ('Right-handed', 'Spin'),
 'R Shepherd': ('Right-handed', 'Pace'),
 'R Shukla': ('Right-handed', 'Pace'),
 'R Tewatia': ('Left-handed', 'Spin'),
 'R Vinay Kumar': ('Right-handed', 'Pace'),
 'RA Bawa': ('Left-handed', 'Pace'),
 'RA Jadeja': ('Left-handed', 'Spin'),
 'RA Shaikh': ('Left-handed', 'Pace'),
 'RA Tripathi': ('Right-handed', 'Pace'),
 'RB Richardson': ('Right-handed', 'Pace'),
 'RB Tiffin': ('Right-handed', None),
 'RD Chahar': ('Right-handed', 'Spin'),
 'RD Gaikwad': ('Right-handed', 'Spin'),
 'RD Rickelton': ('Left-handed', None),
 'RE Levi': ('Right-handed', 'Pace'),
 'RE van der Merwe': ('Right-handed', 'Spin'),
 'RG More': ('Right-handed', 'Pace'),
 'RG Sharma': ('Right-handed', 'Spin'),
 'RJ Gleeson': ('Right-handed', 'Pace'),
 'RJ Harris': ('Right-handed', 'Pace'),
 'RJ Peterson': ('Left-handed', 'Spin'),
 'RJ Quiney': ('Left-handed', 'Pace'),
 'RJ Tucker': ('Left-handed', 'Pace'),
 'RJW Topley': ('Right-handed', 'Pace'),
 'RK Bhui': ('Right-handed', 'Spin'),
 'RK Illingworth': ('Right-handed', 'Spin'),
 'RK Singh': ('Left-handed', 'Spin'),
 'RM Patidar': ('Right-handed', 'Spin'),
 'RN ten Doeschate': ('Right-handed', 'Pace'),
 'RP Meredith': ('Right-handed', 'Pace'),
 'RP Singh': ('Right-handed', 'Pace'),
 'RR Bhatkal': ('Right-handed', 'Pace'),
 'RR Bose': ('Right-handed', 'Pace'),
 'RR Jadeja': ('Right-handed', 'Pace'),
 'RR Pant': ('Left-handed', None),
 'RR Powar': ('Right-handed', 'Spin'),
 'RR Raje': ('Right-handed', 'Pace'),
 'RR Rossouw': ('Left-handed', 'Spin'),
 'RR Sarwan': ('Right-handed', 'Spin'),
 'RS Bopara': ('Right-handed', 'Pace'),
 'RS Gavaskar': ('Left-handed', 'Spin'),
 'RS Hangargekar': ('Right-handed', 'Pace'),
 'RS Madugalle': ('Right-handed', 'Spin'),
 'RS Mahanama': ('Right-handed', None),
 'RS Sodhi': ('Right-handed', 'Pace'),
 'RT Ponting': ('Right-handed', 'Pace'),
 'RV Gomez': ('Right-handed', 'Pace'),
 'RV Patel': ('Right-handed', 'Pace'),
 'RV Pawar': ('Left-handed', 'Spin'),
 'RV Uthappa': ('Right-handed', 'Pace'),
 'RW Price': ('Right-handed', 'Spin'),
 'Raghu Sharma': ('Right-handed', 'Spin'),
 'Rahmanullah Gurbaz': ('Right-handed', None),
 'Raju Mukherjee': ('Right-handed', None),
 'Ramandeep Singh': ('Right-handed', 'Pace'),
 'Rashid Khan': ('Right-handed', 'Spin'),
 'Rasikh Salam': ('Right-handed', 'Pace'),
 'Ravi Bishnoi': ('Right-handed', 'Spin'),
 'S Anirudha': ('Right-handed', None),
 'S Aravind': ('Left-handed', 'Pace'),
 'S Badree': ('Right-handed', 'Spin'),
 'S Badrinath': ('Right-handed', 'Spin'),
 'S Chanderpaul': ('Left-handed', 'Spin'),
 'S Chaturvedi': ('Right-handed', None),
 'S Dhawan': ('Left-handed', 'Spin'),
 'S Dube': ('Left-handed', 'Pace'),
 'S Gopal': ('Right-handed', 'Spin'),
 'S Joseph': ('Left-handed', 'Pace'),
 'S Kaul': ('Right-handed', 'Pace'),
 'S Kaushik': ('Right-handed', 'Spin'),
 'S Ladda': ('Right-handed', 'Spin'),
 'S Lamichhane': ('Right-handed', 'Spin'),
 'S Midhun': ('Right-handed', 'Spin'),
 'S Nadeem': ('Right-handed', 'Spin'),
 'S Narwal': ('Left-handed', 'Pace'),
 'S Rana': ('Right-handed', 'Pace'),
 'S Randiv': ('Right-handed', 'Spin'),
 'S Sandeep Warrier': ('Right-handed', 'Pace'),
 'S Sohal': ('Right-handed', 'Spin'),
 'S Sreesanth': ('Right-handed', 'Pace'),
 'S Sriram': ('Left-handed', 'Spin'),
 'S Tyagi': ('Right-handed', 'Pace'),
 'S Venkataraghavan': ('Right-handed', 'Spin'),
 'S Vidyut': ('Left-handed', 'Spin'),
 'SA Abbott': ('Right-handed', 'Pace'),
 'SA Asnodkar': ('Right-handed', 'Spin'),
 'SA Satbhai': ('Right-handed', None),
 'SA Yadav': ('Right-handed', 'Mixed'),
 'SB Bangar': ('Right-handed', 'Pace'),
 'SB Dubey': ('Left-handed', 'Spin'),
 'SB Jakati': ('Left-handed', 'Spin'),
 'SB Joshi': ('Left-handed', 'Spin'),
 'SB Styris': ('Right-handed', 'Pace'),
 'SB Wagh': ('Left-handed', 'Pace'),
 'SC Ganguly': ('Left-handed', 'Pace'),
 'SC Kuggeleijn': ('Right-handed', 'Pace'),
 'SD Chitnis': ('Right-handed', 'Spin'),
 'SD Hope': ('Right-handed', None),
 'SD Lad': ('Right-handed', 'Spin'),
 'SE Bond': ('Right-handed', 'Pace'),
 'SE Marsh': ('Left-handed', 'Spin'),
 'SE Rutherford': ('Left-handed', 'Pace'),
 'SH Johnson': ('Left-handed', 'Pace'),
 'SJ Srivastava': ('Right-handed', 'Pace'),
 'SK Porel': ('Right-handed', 'Pace'),
 'SK Raina': ('Left-handed', 'Spin'),
 'SK Rasheed': ('Right-handed', 'Spin'),
 'SK Tarapore': ('Right-handed', 'Spin'),
 'SK Trivedi': ('Right-handed', 'Pace'),
 'SK Warne': ('Right-handed', 'Spin'),
 'SL Malinga': ('Right-handed', 'Pace'),
 'SL Shastri': ('Right-handed', 'Spin'),
 'SM Boland': ('Right-handed', 'Pace'),
 'SM Curran': ('Left-handed', 'Pace'),
 'SM Harwood': ('Right-handed', 'Pace'),
 'SM Katich': ('Left-handed', 'Spin'),
 'SM Pollock': ('Right-handed', 'Pace'),
 'SMSM Senanayake': ('Right-handed', 'Spin'),
 'SN Khan': ('Right-handed', 'Spin'),
 'SN Thakur': ('Right-handed', 'Pace'),
 'SO Hetmyer': ('Left-handed', None),
 'SP Fleming': ('Left-handed', None),
 'SP Goswami': ('Left-handed', None),
 'SP Jackson': ('Right-handed', None),
 'SP Narine': ('Left-handed', 'Spin'),
 'SPD Smith': ('Right-handed', 'Spin'),
 'SR Tendulkar': ('Right-handed', 'Spin'),
 'SR Watson': ('Right-handed', 'Pace'),
 'SS Agarwal': ('Right-handed', 'Spin'),
 'SS Cottrell': ('Right-handed', 'Pace'),
 'SS Hazare': ('Right-handed', 'Spin'),
 'SS Iyer': ('Right-handed', 'Spin'),
 'SS Mundhe': ('Right-handed', 'Pace'),
 'SS Prabhudessai': ('Right-handed', 'Pace'),
 'SS Raul': ('Right-handed', 'Spin'),
 'SS Sarkar': ('Right-handed', 'Pace'),
 'SS Shaikh': ('Right-handed', 'Pace'),
 'SS Tiwary': ('Left-handed', None),
 'SSB Magala': ('Right-handed', 'Pace'),
 'ST Jayasuriya': ('Left-handed', 'Spin'),
 'STR Binny': ('Right-handed', 'Pace'),
 'SV Samson': ('Right-handed', None),
 'SW Billings': ('Right-handed', None),
 'SW Tait': ('Right-handed', 'Pace'),
 'SZ Mulani': ('Left-handed', 'Spin'),
 'Sachin Baby': ('Left-handed', 'Spin'),
 'Sakib Hussain': ('Right-handed', 'Pace'),
 'Salman Butt': ('Left-handed', 'Spin'),
 'Sameer Rizvi': ('Right-handed', 'Spin'),
 'Sandeep Sharma': ('Right-handed', 'Pace'),
 'Sanjay Verma': ('Right-handed', 'Spin'),
 'Sanvir Singh': ('Right-handed', 'Pace'),
 'Saurav Chauhan': ('Left-handed', 'Spin'),
 'Sediqullah Atal': ('Left-handed', None),
 'Shahbaz Ahmed': ('Left-handed', 'Spin'),
 'Shahid Afridi': ('Right-handed', 'Spin'),
 'Shakib Al Hasan': ('Left-handed', 'Spin'),
 'Shakti Singh': ('Right-handed', 'Pace'),
 'Shashank Singh': ('Right-handed', 'Mixed'),
 'Shivam Mavi': ('Right-handed', 'Pace'),
 'Shivam Sharma': ('Right-handed', 'Spin'),
 'Shivam Singh': ('Right-handed', 'Spin'),
 'Shoaib Ahmed': ('Right-handed', 'Pace'),
 'Shoaib Akhtar': ('Right-handed', 'Pace'),
 'Shoaib Malik': ('Right-handed', 'Spin'),
 'Shubman Gill': ('Right-handed', 'Spin'),
 'Sikandar Raza': ('Right-handed', 'Spin'),
 'Simarjeet Singh': ('Right-handed', 'Pace'),
 'Sohail Tanvir': ('Left-handed', 'Pace'),
 'Sonu Yadav': ('Right-handed', 'Pace'),
 'Subhransu Senapati': ('Right-handed', 'Pace'),
 'Subroto Das': ('Right-handed', None),
 'Sumit Kumar': ('Right-handed', 'Pace'),
 'Sunny Gupta': ('Right-handed', 'Spin'),
 'Sunny Singh': ('Right-handed', 'Pace'),
 'Suryansh Shedge': ('Right-handed', None),
 'Suyash Sharma': ('Right-handed', 'Spin'),
 'Swapnil Singh': ('Right-handed', 'Spin'),
 'T Banton': ('Right-handed', None),
 'T Henderson': ('Right-handed', 'Pace'),
 'T Kohler-Cadmore': ('Right-handed', 'Spin'),
 'T Kohli': ('Right-handed', 'Pace'),
 'T Mishra': ('Right-handed', 'Pace'),
 'T Natarajan': ('Left-handed', 'Pace'),
 'T Shamsi': ('Right-handed', 'Spin'),
 'T Stubbs': ('Right-handed', 'Spin'),
 'T Taibu': ('Right-handed', 'Pace'),
 'T Thushara': ('Left-handed', 'Pace'),
 'T Vijay': ('Right-handed', 'Spin'),
 'TA Boult': ('Right-handed', 'Pace'),
 'TD Paine': ('Right-handed', 'Pace'),
 'TG Southee': ('Right-handed', 'Pace'),
 'TH David': ('Right-handed', 'Spin'),
 'TH Wijewardene': ('Left-handed', 'Pace'),
 'TK Curran': ('Right-handed', 'Pace'),
 'TL Seifert': ('Right-handed', None),
 'TL Suman': ('Right-handed', 'Spin'),
 'TM Dilshan': ('Right-handed', 'Spin'),
 'TM Head': ('Left-handed', 'Spin'),
 'TM Srivastava': ('Left-handed', 'Pace'),
 'TP Sudhindra': ('Left-handed', 'Pace'),
 'TR Birt': ('Left-handed', 'Pace'),
 'TS Mills': ('Right-handed', 'Pace'),
 'TU Deshpande': ('Left-handed', 'Pace'),
 'Talat Ali': ('Right-handed', 'Pace'),
 'Tanay Thyagarajan': ('Left-handed', 'Spin'),
 'Tanush Kotian': ('Right-handed', 'Spin'),
 'Tapan Sharma': ('Right-handed', 'Pace'),
 'Tejas Baroka': ('Right-handed', 'Spin'),
 'Tilak Varma': ('Left-handed', 'Spin'),
 'U Kaul': ('Left-handed', None),
 'UA Birla': ('Right-handed', 'Pace'),
 'UBT Chand': ('Right-handed', 'Spin'),
 'UT Khawaja': ('Left-handed', 'Pace'),
 'UT Yadav': ('Right-handed', 'Pace'),
 'UV Gandhe': ('Right-handed', 'Spin'),
 'Umar Gul': ('Right-handed', 'Pace'),
 'Umran Malik': ('Right-handed', 'Pace'),
 'Urvil Patel': ('Right-handed', None),
 'V Kaverappa': ('Right-handed', 'Pace'),
 'V Kohli': ('Right-handed', 'Pace'),
 'V Narayan Kutty': ('Right-handed', None),
 'V Nigam': ('Right-handed', 'Spin'),
 'V Pratap Singh': ('Right-handed', 'Pace'),
 'V Sehwag': ('Right-handed', 'Spin'),
 'V Shankar': ('Right-handed', 'Pace'),
 'V Viyaskanth': ('Right-handed', 'Spin'),
 'VG Arora': ('Right-handed', 'Pace'),
 'VH Zol': ('Left-handed', 'Spin'),
 'VK Sharma': ('Right-handed', None),
 'VR Aaron': ('Right-handed', 'Pace'),
 'VR Iyer': ('Left-handed', 'Pace'),
 'VRV Singh': ('Right-handed', 'Pace'),
 'VS Malik': ('Right-handed', 'Pace'),
 'VS Yeligati': ('Right-handed', 'Spin'),
 'VVS Laxman': ('Right-handed', 'Spin'),
 'VY Mahesh': ('Right-handed', 'Pace'),
 'Vijaykumar Vyshak': ('Right-handed', 'Pace'),
 'Virat Singh': ('Left-handed', 'Spin'),
 'Vishnu Vinod': ('Right-handed', None),
 'Vivrant Sharma': ('Left-handed', 'Spin'),
 'W Jaffer': ('Right-handed', 'Spin'),
 "W O'Rourke": ('Right-handed', 'Pace'),
 'WA Mota': ('Right-handed', 'Pace'),
 'WD Parnell': ('Left-handed', 'Pace'),
 'WG Jacks': ('Right-handed', 'Spin'),
 'WP Saha': ('Right-handed', None),
 'WPUJC Vaas': ('Left-handed', 'Pace'),
 'Washington Sundar': ('Left-handed', 'Spin'),
 'X Thalaivan Sargunam': ('Right-handed', 'Spin'),
 'XC Bartlett': ('Right-handed', 'Pace'),
 'Y Gnaneswara Rao': ('Right-handed', 'Pace'),
 'Y Nagar': ('Right-handed', 'Spin'),
 'Y Prithvi Raj': ('Left-handed', 'Pace'),
 'Y Venugopal Rao': ('Right-handed', 'Spin'),
 'YA Abdulla': ('Left-handed', 'Pace'),
 'YBK Jaiswal': ('Left-handed', 'Spin'),
 'YC Barde': ('Right-handed', 'Pace'),
 'YK Pathan': ('Right-handed', 'Spin'),
 'YS Chahal': ('Right-handed', 'Spin'),
 'YV Dhull': ('Right-handed', 'Spin'),
 'YV Takawale': ('Right-handed', None),
 'Yash Dayal': ('Right-handed', 'Pace'),
 'Yash Thakur': ('Right-handed', 'Pace'),
 'Yashpal Sharma': ('Right-handed', 'Pace'),
 'Yashpal Singh': ('Right-handed', 'Pace'),
 'Younis Khan': ('Right-handed', 'Mixed'),
 'Yudhvir Singh': ('Right-handed', 'Pace'),
 'Yuvraj Singh': ('Left-handed', 'Spin'),
 'Z Khan': ('Right-handed', 'Pace'),
 'Zeeshan Ansari': ('Right-handed', 'Spin')}

def apply_player_classification_filter(frame, mode, selection):
    frame = frame.copy()
    if mode == "Batting":
        player_column = "Batter"
        class_column = "Batting Hand"
        class_index = 0
    else:
        player_column = "Bowler"
        class_column = "Bowling Type"
        class_index = 1
    frame[class_column] = frame[player_column].map(
        lambda player: PLAYER_CLASSIFICATIONS.get(str(player), (None, None))[class_index]
    ).fillna("Unclassified")
    if selection != "All":
        frame = frame[frame[class_column] == selection]
    return frame

st.set_page_config(page_title="IPL Analytics", layout="wide")
st.title("IPL Analytics")

st.sidebar.header("Filters")
mode = st.sidebar.radio(
    "Performance Analysis",
    [
        "Batting", "Bowling", "Batter-Bowler Matchup",
        "Match Scorecard", "Team Analysis", "Team Comparison",
        "Season Points Table",
    ],
)
if mode == "Match Scorecard":
    scorecard_path = Path(__file__).with_name("ipl_match_scorecards.json")
    if not scorecard_path.exists():
        st.error("Add ipl_match_scorecards.json beside streamlit_app.py to view scorecards.")
        st.stop()

    with scorecard_path.open(encoding="utf-8") as scorecard_file:
        scorecard_matches = json.load(scorecard_file)
    if not scorecard_matches:
        st.info("No match scorecards are available.")
        st.stop()

    available_seasons = sorted(
        {match["season"] for match in scorecard_matches},
        key=lambda season: int(re.search(r"\d{4}", season).group())
        if re.search(r"\d{4}", season) else 0,
        reverse=True,
    )
    selected_scorecard_season = st.sidebar.selectbox(
        "Season", available_seasons
    )
    season_matches = [
        match for match in scorecard_matches
        if match["season"] == selected_scorecard_season
    ]
    available_teams = sorted(
        {team for match in season_matches for team in match["teams"]}
    )
    selected_scorecard_team = st.sidebar.selectbox(
        "Team", ["All Teams", *available_teams]
    )
    if selected_scorecard_team != "All Teams":
        season_matches = [
            match for match in season_matches
            if selected_scorecard_team in match["teams"]
        ]

    match_labels = {}
    for match in sorted(season_matches, key=lambda item: (item["date"], item["match_id"]), reverse=True):
        teams_label = " vs ".join(match["teams"])
        label = f"{match['date']} — {teams_label} — {match['venue']}"
        if label in match_labels:
            label += f" — {match['match_id']}"
        match_labels[label] = match

    selected_match_label = st.sidebar.selectbox(
        "Match", list(match_labels.keys())
    )
    selected_match = match_labels[selected_match_label]
    st.subheader(" vs ".join(selected_match["teams"]))
    st.write(f"{selected_match['date']} · {selected_match['venue']}")
    st.write(selected_match["result"])

    extra_labels = {
        "byes": "b", "legbyes": "lb", "wides": "w",
        "noballs": "nb", "penalty": "p",
    }
    for innings_number, innings in enumerate(selected_match["innings"], start=1):
        st.subheader(f"{innings['team']} — Innings {innings_number}")
        total_col, overs_col, extras_col = st.columns(3)
        total_col.metric("Total", f"{innings['total']}/{innings['wickets']}")
        overs_col.metric("Overs", innings["overs"])
        extras_col.metric("Extras", innings["extras_total"])

        extras_detail = [
            f"{extra_labels[key]} {value}"
            for key, value in innings["extras"].items()
            if value
        ]
        st.write(
            "Extras: " + (", ".join(extras_detail) if extras_detail else "0")
        )

        batting_table = pd.DataFrame(innings["batting"])
        batting_columns = [
            "Batter", "Dismissal", "Runs", "Balls", "4s", "6s", "Strike Rate"
        ]
        if not batting_table.empty:
            batting_table = batting_table[batting_columns].copy()
            batting_table["Strike Rate"] = batting_table["Strike Rate"].map(
                lambda value: "N/A" if pd.isna(value) else f"{value:.2f}"
            )
            st.dataframe(batting_table, use_container_width=True, hide_index=True)

        if innings["did_not_bat"]:
            st.write("Did not bat: " + ", ".join(innings["did_not_bat"]))
        if innings["fall_of_wickets"]:
            st.write("Fall of wickets: " + "; ".join(innings["fall_of_wickets"]))

        bowling_table = pd.DataFrame(innings["bowling"])
        bowling_columns = ["Bowler", "Overs", "Maidens", "Runs", "Wickets", "Economy"]
        if not bowling_table.empty:
            bowling_table = bowling_table[bowling_columns].copy()
            bowling_table["Economy"] = bowling_table["Economy"].map(
                lambda value: "N/A" if pd.isna(value) else f"{value:.2f}"
            )
            st.dataframe(bowling_table, use_container_width=True, hide_index=True)
    st.stop()

if mode == "Team Analysis":
    scorecard_path = Path(__file__).with_name("ipl_match_scorecards.json")
    if not scorecard_path.exists():
        st.error("Add ipl_match_scorecards.json beside streamlit_app.py to view team analysis.")
        st.stop()

    with scorecard_path.open(encoding="utf-8") as scorecard_file:
        scorecard_matches = json.load(scorecard_file)
    if not scorecard_matches:
        st.info("No match data is available for team analysis.")
        st.stop()

    available_seasons = sorted(
        {match["season"] for match in scorecard_matches},
        key=lambda season: int(re.search(r"\d{4}", season).group())
        if re.search(r"\d{4}", season) else 0,
        reverse=True,
    )
    selected_team_season = st.sidebar.selectbox(
        "Season", available_seasons
    )
    season_matches = [
        match for match in scorecard_matches
        if match["season"] == selected_team_season
    ]
    available_teams = sorted(
        {team for match in season_matches for team in match["teams"]}
    )
    selected_team = st.sidebar.selectbox("Team", available_teams)
    team_matches = [
        match for match in season_matches
        if selected_team in match["teams"]
    ]
    team_analysis_view = st.sidebar.selectbox(
        "Team Analysis View",
        ["Season Summary", "Opposition-by-Opposition"],
    )

    if team_analysis_view == "Opposition-by-Opposition":
        opposition_rows = []
        for match in team_matches:
            opponent = next(
                team for team in match["teams"] if team != selected_team
            )
            winner = match.get("winner")
            if not winner:
                result_text = str(match.get("result", "")).strip()
                winner = next(
                    (
                        team for team in match["teams"]
                        if result_text.startswith(f"{team} won")
                    ),
                    None,
                )
            result_text = str(match.get("result", "")).lower()
            team_innings_for_match = next(
                (
                    innings for innings in match["innings"][:2]
                    if innings["team"] == selected_team
                ),
                None,
            )
            opposition_rows.append(
                {
                    "Match ID": match["match_id"],
                    "Opposition": opponent,
                    "Result": (
                        "Win" if winner == selected_team
                        else "Loss" if winner in match["teams"]
                        else "Tie" if "tie" in result_text
                        else "No Result"
                    ),
                    "Team Total": (
                        team_innings_for_match["total"]
                        if team_innings_for_match else None
                    ),
                }
            )

        opposition_data = pd.DataFrame(opposition_rows)
        opposition_data["Team Total"] = pd.to_numeric(
            opposition_data["Team Total"], errors="coerce"
        )
        opposition_summary = opposition_data.groupby(
            "Opposition", as_index=False
        ).agg(
            Matches=("Match ID", "nunique"),
            Wins=("Result", lambda values: int((values == "Win").sum())),
            Losses=("Result", lambda values: int((values == "Loss").sum())),
            Ties=("Result", lambda values: int((values == "Tie").sum())),
            **{
                "No Results": ("Result", lambda values: int((values == "No Result").sum())),
                "Average Team Total": ("Team Total", "mean"),
            },
        )
        decisions = opposition_summary["Wins"] + opposition_summary["Losses"]
        opposition_summary["Win %"] = (
            100 * opposition_summary["Wins"] / decisions.replace(0, pd.NA)
        )
        opposition_summary = opposition_summary.sort_values(
            ["Win %", "Matches"], ascending=[False, False], na_position="last"
        )
        st.subheader(
            f"{selected_team} — Performance by Opposition ({selected_team_season})"
        )
        opposition_display = opposition_summary.copy()
        for column in ["Win %", "Average Team Total"]:
            opposition_display[column] = opposition_display[column].map(
                lambda value: "N/A" if pd.isna(value) else f"{value:.2f}"
            )
        st.dataframe(
            opposition_display,
            use_container_width=True,
            hide_index=True,
        )
        st.bar_chart(
            opposition_summary.set_index("Opposition")[["Win %"]],
            y_label="Win %",
        )
        st.stop()

    match_results = []
    team_innings = []
    for match in team_matches:
        match_id = match["match_id"]
        result_text = str(match.get("result", "")).strip()
        winner = match.get("winner") or next(
            (
                team for team in match["teams"]
                if result_text.startswith(f"{team} won")
            ),
            None,
        )
        if winner == selected_team:
            result_status = "Win"
        elif winner in match["teams"]:
            result_status = "Loss"
        elif "tie" in result_text.lower():
            result_status = "Tie"
        else:
            result_status = "No Result"
        match_results.append({"Match ID": match_id, "Result": result_status})

        for innings_number, innings in enumerate(match["innings"][:2]):
            if innings["team"] == selected_team:
                team_innings.append(
                    {
                        "Match ID": match_id,
                        "Context": "Batting First" if innings_number == 0 else "Chasing",
                        "Total": innings["total"],
                    }
                )

    results_df = pd.DataFrame(match_results)
    innings_df = pd.DataFrame(team_innings)

    def team_summary(context):
        if context == "Overall":
            context_results = results_df
            context_innings = innings_df
        else:
            context_innings = innings_df[innings_df["Context"] == context]
            context_match_ids = set(context_innings["Match ID"])
            context_results = results_df[
                results_df["Match ID"].isin(context_match_ids)
            ]
        wins = int((context_results["Result"] == "Win").sum())
        losses = int((context_results["Result"] == "Loss").sum())
        ties = int((context_results["Result"] == "Tie").sum())
        no_results = int((context_results["Result"] == "No Result").sum())
        decisions = wins + losses
        win_percentage = 100 * wins / decisions if decisions else pd.NA
        average_total = (
            context_innings["Total"].mean()
            if not context_innings.empty else pd.NA
        )
        return {
            "Context": context,
            "Matches": int(context_results["Match ID"].nunique()),
            "Wins": wins,
            "Losses": losses,
            "Ties": ties,
            "No Results": no_results,
            "Win %": win_percentage,
            "Average Team Total": average_total,
        }

    summary = pd.DataFrame(
        [team_summary(context) for context in ["Overall", "Batting First", "Chasing"]]
    )
    overall = summary.iloc[0]
    st.subheader(f"{selected_team} — Team Analysis")
    metric_cols = st.columns(4)
    metric_cols[0].metric("Matches", int(overall["Matches"]))
    metric_cols[1].metric("Wins", int(overall["Wins"]))
    metric_cols[2].metric("Losses", int(overall["Losses"]))
    metric_cols[3].metric(
        "Win %",
        "N/A" if pd.isna(overall["Win %"]) else f"{overall['Win %']:.2f}%",
    )

    st.subheader("Batting First vs Chasing")
    summary_display = summary.round(2)
    for column in ["Win %", "Average Team Total"]:
        summary_display[column] = summary_display[column].map(
            lambda value: "N/A" if pd.isna(value) else f"{value:.2f}"
        )
    st.dataframe(
        summary_display,
        use_container_width=True,
        hide_index=True,
    )
    comparison_chart = summary[
        summary["Context"].isin(["Batting First", "Chasing"])
    ].set_index("Context")[["Average Team Total"]]
    st.bar_chart(comparison_chart, y_label="Average Team Total")
    st.stop()

if mode == "Team Comparison":
    scorecard_path = Path(__file__).with_name("ipl_match_scorecards.json")
    if not scorecard_path.exists():
        st.error("Add ipl_match_scorecards.json beside streamlit_app.py to compare teams.")
        st.stop()

    with scorecard_path.open(encoding="utf-8") as scorecard_file:
        scorecard_matches = json.load(scorecard_file)
    if not scorecard_matches:
        st.info("No match data is available for team comparison.")
        st.stop()

    available_seasons = sorted(
        {match["season"] for match in scorecard_matches},
        key=lambda season: int(re.search(r"\d{4}", season).group())
        if re.search(r"\d{4}", season) else 0,
        reverse=True,
    )
    comparison_seasons = ["All Seasons", *available_seasons]
    selected_comparison_season = st.sidebar.selectbox(
        "Season", comparison_seasons, index=0, key="team_comparison_season"
    )
    season_matches = (
        scorecard_matches
        if selected_comparison_season == "All Seasons"
        else [
            match for match in scorecard_matches
            if match["season"] == selected_comparison_season
        ]
    )
    available_teams = sorted(
        {team for match in season_matches for team in match["teams"]}
    )
    selected_teams = st.sidebar.multiselect(
        "Teams to Compare",
        available_teams,
        default=[],
        placeholder="Select two teams",
    )
    if selected_comparison_season == "All Seasons":
        st.caption(
            "Historical team names are shown as recorded in each season."
        )
    if len(selected_teams) != 2:
        st.info("Select exactly two teams to compare their season records.")
        st.stop()

    comparison_rows = []
    average_totals_by_context = {
        "Batting First": {},
        "Chasing": {},
    }
    for team in selected_teams:
        team_matches = [
            match for match in season_matches if team in match["teams"]
        ]
        status_by_match = {}
        totals_by_context = {"Batting First": {}, "Chasing": {}}
        for match in team_matches:
            result_text = str(match.get("result", "")).strip()
            winner = match.get("winner") or next(
                (
                    match_team for match_team in match["teams"]
                    if result_text.startswith(f"{match_team} won")
                ),
                None,
            )
            if winner == team:
                status_by_match[match["match_id"]] = "Win"
            elif winner in match["teams"]:
                status_by_match[match["match_id"]] = "Loss"
            elif "tie" in result_text.lower():
                status_by_match[match["match_id"]] = "Tie"
            else:
                status_by_match[match["match_id"]] = "No Result"

            for innings_number, innings in enumerate(match["innings"][:2]):
                if innings["team"] == team:
                    context = "Batting First" if innings_number == 0 else "Chasing"
                    totals_by_context[context][match["match_id"]] = innings["total"]

        all_totals = [
            total
            for context_totals in totals_by_context.values()
            for total in context_totals.values()
        ]
        for context in ["Overall", "Batting First", "Chasing"]:
            if context == "Overall":
                match_ids = set(status_by_match)
                totals = all_totals
            else:
                context_totals = totals_by_context[context]
                match_ids = set(context_totals)
                totals = list(context_totals.values())
            statuses = [status_by_match[match_id] for match_id in match_ids]
            wins = statuses.count("Win")
            losses = statuses.count("Loss")
            ties = statuses.count("Tie")
            no_results = statuses.count("No Result")
            decisions = wins + losses
            win_percentage = 100 * wins / decisions if decisions else None
            average_total = sum(totals) / len(totals) if totals else None
            comparison_rows.append(
                {
                    "Team": team,
                    "Context": context,
                    "Matches": len(match_ids),
                    "Wins": wins,
                    "Losses": losses,
                    "Ties": ties,
                    "No Results": no_results,
                    "Win %": "N/A" if win_percentage is None else f"{win_percentage:.2f}%",
                    "Average Team Total": "N/A" if average_total is None else f"{average_total:.2f}",
                }
            )
            if context != "Overall":
                average_totals_by_context[context][team] = average_total

    st.subheader(
        f"Team Comparison — {selected_comparison_season}"
    )
    st.dataframe(
        pd.DataFrame(comparison_rows),
        use_container_width=True,
        hide_index=True,
    )

    comparison_chart = pd.DataFrame.from_dict(
        average_totals_by_context, orient="index"
    ).reindex(["Batting First", "Chasing"])
    st.subheader("Average Team Total — Batting First vs Chasing")
    st.bar_chart(comparison_chart, y_label="Average Team Total")
    st.stop()

if mode == "Season Points Table":
    scorecard_path = Path(__file__).with_name("ipl_match_scorecards.json")
    if not scorecard_path.exists():
        st.error("Add ipl_match_scorecards.json beside streamlit_app.py to view points tables.")
        st.stop()

    with scorecard_path.open(encoding="utf-8") as scorecard_file:
        scorecard_matches = json.load(scorecard_file)
    league_matches = [
        match for match in scorecard_matches
        if match.get("is_league_match", False)
    ]
    if not league_matches:
        st.info("No league match data is available for points tables.")
        st.stop()

    available_seasons = sorted(
        {match["season"] for match in league_matches},
        key=lambda season: int(re.search(r"\d{4}", season).group())
        if re.search(r"\d{4}", season) else 0,
        reverse=True,
    )
    selected_points_season = st.sidebar.selectbox(
        "Season", available_seasons, key="points_table_season"
    )
    season_matches = [
        match for match in league_matches
        if match["season"] == selected_points_season
    ]
    points_by_team = {}

    for match in season_matches:
        teams = match["teams"]
        for team in teams:
            points_by_team.setdefault(
                team,
                {
                    "Played": 0, "Won": 0, "Lost": 0, "Tied": 0,
                    "No Result": 0, "Super Overs": 0, "Points": 0,
                    "For Runs": 0, "For Balls": 0,
                    "Against Runs": 0, "Against Balls": 0,
                },
            )
            points_by_team[team]["Played"] += 1

        winner = match.get("winner")
        outcome_result = str(match.get("outcome_result", "")).strip().lower()
        result_text = str(match.get("result", "")).strip().lower()
        is_tied_score = outcome_result == "tie" or result_text == "tie"
        is_no_result = (
            outcome_result in {"no result", "abandoned"}
            or "no result" in result_text
            or "abandoned" in result_text
        )
        if winner in teams:
            points_by_team[winner]["Won"] += 1
            points_by_team[winner]["Points"] += 2
            loser = next(team for team in teams if team != winner)
            points_by_team[loser]["Lost"] += 1
            if is_tied_score:
                for team in teams:
                    points_by_team[team]["Super Overs"] += 1
        elif is_tied_score:
            for team in teams:
                points_by_team[team]["Tied"] += 1
                points_by_team[team]["Points"] += 1
        elif is_no_result:
            for team in teams:
                points_by_team[team]["No Result"] += 1
                points_by_team[team]["Points"] += 1
        else:
            st.warning(
                f"Match {match['match_id']} has no recorded winner, tie, or no-result outcome; it was excluded from points."
            )

        innings = match.get("innings", [])[:2]
        if not (winner in teams or is_tied_score) or len(innings) < 2:
            continue

        first, second = innings
        scheduled_balls = int(match.get("scheduled_overs", 20)) * 6
        second_target = second.get("target") or {}
        second_quota = int(second_target.get("overs", match.get("scheduled_overs", 20))) * 6
        method = str(match.get("method", "")).lower()
        is_dls = method in {"d/l", "dls", "d/l/s"}

        if is_dls and "runs" in second_target:
            first_runs_for_nrr = max(0, int(second_target["runs"]) - 1)
            first_balls_for_nrr = second_quota
        else:
            first_runs_for_nrr = int(first["total"])
            first_balls_for_nrr = (
                scheduled_balls
                if int(first["wickets"]) >= 10
                else int(first["legal_balls"])
            )
        second_runs_for_nrr = int(second["total"])
        second_balls_for_nrr = (
            second_quota
            if int(second["wickets"]) >= 10
            else int(second["legal_balls"])
        )

        first_stats = points_by_team[first["team"]]
        second_stats = points_by_team[second["team"]]
        first_stats["For Runs"] += first_runs_for_nrr
        first_stats["For Balls"] += first_balls_for_nrr
        first_stats["Against Runs"] += second_runs_for_nrr
        first_stats["Against Balls"] += second_balls_for_nrr
        second_stats["For Runs"] += second_runs_for_nrr
        second_stats["For Balls"] += second_balls_for_nrr
        second_stats["Against Runs"] += first_runs_for_nrr
        second_stats["Against Balls"] += first_balls_for_nrr

    def points_overs(balls):
        return f"{balls // 6}.{balls % 6}"

    points_rows = []
    for team, stats in points_by_team.items():
        if stats["For Balls"] and stats["Against Balls"]:
            nrr = (
                6 * stats["For Runs"] / stats["For Balls"]
                - 6 * stats["Against Runs"] / stats["Against Balls"]
            )
        else:
            nrr = 0.0
        points_rows.append(
            {
                "Team": team,
                "Played": stats["Played"],
                "Won": stats["Won"],
                "Lost": stats["Lost"],
                "Tied": stats["Tied"],
                "No Result": stats["No Result"],
                "Super Overs": stats["Super Overs"],
                "Points": stats["Points"],
                "NRR": nrr,
                "For": f"{stats['For Runs']}/{points_overs(stats['For Balls'])}",
                "Against": f"{stats['Against Runs']}/{points_overs(stats['Against Balls'])}",
            }
        )

    points_rows.sort(
        key=lambda row: (
            -row["Points"], -row["Won"], -row["NRR"],
            row["Team"],
        )
    )
    previous_key = None
    previous_position = 0
    for index, row in enumerate(points_rows, start=1):
        rank_key = (
            row["Points"], row["Won"], row["NRR"]
        )
        if rank_key != previous_key:
            previous_position = index
            previous_key = rank_key
        row["Position"] = previous_position

    points_table = pd.DataFrame(points_rows)
    points_table["NRR"] = points_table["NRR"].map(lambda value: f"{value:.3f}")
    points_table = points_table[
        [
            "Position", "Team", "Played", "Won", "Lost", "Tied",
            "No Result", "Super Overs", "Points", "NRR", "For", "Against",
        ]
    ]
    st.subheader(f"{selected_points_season} Points Table")
    st.dataframe(points_table, use_container_width=True, hide_index=True)
    st.stop()

if mode == "Batter-Bowler Matchup":
    matchup = pd.read_csv(Path(__file__).with_name("ipl_batter_bowler_matchups.csv"))
    batters = sorted(matchup["Batter"].dropna().unique())
    selected_batters = st.sidebar.multiselect(
        "Batter(s)", batters, default=[], placeholder="Select Batter(s)"
    )
    bowlers = sorted(matchup["Bowler"].dropna().unique())
    selected_bowlers = st.sidebar.multiselect(
        "Bowler(s)", bowlers, default=[], placeholder="Select Bowler(s)"
    )

    seasons = sorted(matchup["Season"].dropna().astype(str).unique(), reverse=True)
    chosen_seasons = st.sidebar.multiselect("Season(s)", seasons, default=seasons)
    matchup = matchup[matchup["Season"].astype(str).isin(chosen_seasons)]
    if not chosen_seasons:
        st.info("Select at least one season to view matchup data.")
        st.stop()

    venues = sorted(matchup["Venue"].dropna().unique())
    selected_venues = st.sidebar.multiselect("Venues", venues)
    if selected_venues:
        matchup = matchup[matchup["Venue"].isin(selected_venues)]
    over_range = st.sidebar.slider("Over Range", min_value=1, max_value=20, value=(1, 20))
    matchup = matchup[matchup["Over"].between(over_range[0], over_range[1])]
    if matchup.empty:
        st.info("No matchup records match the selected season, venue, and over range.")
        st.stop()

    if not selected_batters or not selected_bowlers:
        st.info("Select at least one batter and one bowler to view matchup analysis.")
        st.stop()

    selected = matchup[
        matchup["Batter"].isin(selected_batters)
        & matchup["Bowler"].isin(selected_bowlers)
    ]
    if selected.empty:
        st.info("No matchup records are available for the selected players and filters.")
        st.stop()
    total = selected[["Runs", "Balls Faced", "Wickets"]].sum()
    strike_rate = 100 * total["Runs"] / total["Balls Faced"] if total["Balls Faced"] else 0
    st.subheader(f"{', '.join(selected_batters)} vs {', '.join(selected_bowlers)}")
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Runs Scored", int(total["Runs"]))
    c2.metric("Balls Faced", int(total["Balls Faced"]))
    c3.metric("Wickets", int(total["Wickets"]))
    c4.metric("Strike Rate", f"{strike_rate:.2f}")

    pair_summary = selected.groupby(
        ["Batter", "Bowler"], as_index=False
    )[["Runs", "Balls Faced", "Wickets"]].sum()
    pair_summary["Strike Rate"] = (
        100 * pair_summary["Runs"] / pair_summary["Balls Faced"].replace(0, pd.NA)
    )
    pair_summary = pair_summary.rename(columns={"Runs": "Runs Scored"})
    st.subheader("Batter-Bowler Breakdown")
    st.dataframe(pair_summary.round(2), use_container_width=True, hide_index=True)

    by_season = selected.groupby(
        ["Season", "Batter", "Bowler"], as_index=False
    )[["Runs", "Balls Faced", "Wickets"]].sum()
    by_season["Strike Rate"] = (
        100 * by_season["Runs"] / by_season["Balls Faced"].replace(0, pd.NA)
    )
    by_season = by_season.rename(columns={"Runs": "Runs Scored"})
    st.subheader("Season-by-Season")
    st.dataframe(by_season.round(2), use_container_width=True, hide_index=True)
    st.download_button("Export Matchup Data", selected.to_csv(index=False).encode("utf-8"),
                       file_name="ipl_batter_bowler_matchup.csv", mime="text/csv")
    st.stop()
filename = (
    "ipl_batting_by_over.csv"
    if mode == "Batting"
    else "ipl_bowling_by_over.csv"
)
data = pd.read_csv(Path(__file__).with_name(filename))

if mode == "Batting":
    classification_label = "Batting Hand"
    classification_options = ["All", "Right-handed", "Left-handed", "Unclassified"]
else:
    classification_label = "Bowling Type"
    classification_options = ["All", "Pace", "Spin", "Mixed", "Unclassified"]
player_classification = st.sidebar.selectbox(
    classification_label, classification_options, index=0
)
data = apply_player_classification_filter(data, mode, player_classification)

selected_bowling_types = []
if mode == "Batting":
    selected_bowling_types = st.sidebar.multiselect(
        "Bowling Type", ["Pace", "Spin", "Mixed", "Unclassified"]
    )
    if selected_bowling_types:
        data = pd.read_csv(
            Path(__file__).with_name("ipl_player_matchups_by_over.csv")
        )
        data = apply_player_classification_filter(
            data, "Batting", player_classification
        )
        data["Bowling Type"] = data["Bowler"].map(
            lambda player: PLAYER_CLASSIFICATIONS.get(str(player), (None, None))[1]
        ).fillna("Unclassified")
        data = data[data["Bowling Type"].isin(selected_bowling_types)]

player_scope = st.sidebar.radio(
    "Player Scope",
    ["All Players", "Individual Player", "Player Comparison"],
    index=0,
)
individual_player = player_scope == "Individual Player"
comparison_mode = player_scope == "Player Comparison"
player_column = "Batter" if mode == "Batting" else "Bowler"
selected_player = None
selected_comparison_players = []
if individual_player:
    available_players = sorted(data[player_column].dropna().unique())
    selected_player = st.sidebar.selectbox(
        "Player", available_players, index=None, placeholder="Select a Player"
    )
    if selected_player is None:
        st.info("Select a player to view individual performance.")
        st.stop()
elif comparison_mode:
    available_players = sorted(data[player_column].dropna().unique())
    selected_comparison_players = st.sidebar.multiselect(
        "Players to Compare",
        available_players,
        default=[],
        placeholder="Select at least two players",
    )
    if len(selected_comparison_players) < 2:
        st.info("Select at least two players to compare their performance.")
        st.stop()

if mode == "Batting":
    statistical_views = [
        "Overall", "Season-by-Season", "Venue-by-Venue",
        "Opposition-by-Opposition", "Bowler-by-Bowler",
        "Position-by-Position",
    ]
else:
    statistical_views = [
        "Overall", "Season-by-Season", "Venue-by-Venue",
        "Opposition-by-Opposition", "Batter-by-Batter",
    ]
view = st.sidebar.radio("Statistical View", statistical_views)

breakdown_column = None
if view == "Venue-by-Venue":
    breakdown_column = "Venue"
elif view == "Opposition-by-Opposition":
    breakdown_column = "Opponent"
elif mode == "Batting" and view == "Bowler-by-Bowler":
    breakdown_column = "Bowler"
    data = pd.read_csv(Path(__file__).with_name("ipl_player_matchups_by_over.csv"))
elif mode == "Batting" and view == "Position-by-Position":
    breakdown_column = "Batting Position"
elif mode == "Bowling" and view == "Batter-by-Batter":
    breakdown_column = "Batter"
    data = pd.read_csv(Path(__file__).with_name("ipl_player_matchups_by_over.csv"))

data = apply_player_classification_filter(data, mode, player_classification)
if mode == "Batting" and "Bowler" in data.columns:
    data["Bowling Type"] = data["Bowler"].map(
        lambda player: PLAYER_CLASSIFICATIONS.get(str(player), (None, None))[1]
    ).fillna("Unclassified")
    if selected_bowling_types:
        data = data[data["Bowling Type"].isin(selected_bowling_types)]
data["Season"] = data["Season"].astype(str)
data["Date"] = pd.to_datetime(data["Date"], errors="coerce")
data["Innings Key"] = (
    data["Match"].astype(str) + "_" + data["Innings"].astype(str)
)

def season_start(season):
    match = re.search(r"\d{4}", str(season))
    return int(match.group()) if match else 0

seasons = sorted(
    data["Season"].dropna().unique(),
    key=season_start,
    reverse=True,
)
valid_dates = data["Date"].dropna()
if valid_dates.empty:
    st.info("No valid match dates are available for the selected data.")
    st.stop()

date_min = valid_dates.min().date()
date_max = valid_dates.max().date()
time_filter = st.sidebar.radio(
    "Time Filter", ["Season(s)", "Match Date Range"], index=0
)
if time_filter == "Season(s)":
    selected_seasons = st.sidebar.multiselect(
        "Season(s)", seasons, default=seasons
    )
    if not selected_seasons:
        st.info("Select a season to view available match data.")
        st.stop()
    start_date, end_date = date_min, date_max
else:
    selected_seasons = seasons
    st.sidebar.markdown("**Match Date Range**")
    start_date = st.sidebar.date_input(
        "Start Date",
        value=date_min,
        min_value=date_min,
        max_value=date_max,
    )
    end_date = st.sidebar.date_input(
        "End Date",
        value=date_max,
        min_value=start_date,
        max_value=date_max,
    )

over_choice = st.sidebar.selectbox(
    "Over Range",
    [
        "All Overs (1–20)",
        "Custom Range",
        "Powerplay (1–6)",
        "Middle Overs (7–15)",
        "Death Overs (16–20)",
    ],
)

if over_choice == "Custom Range":
    over_range = st.sidebar.slider(
        "Over Range", min_value=1, max_value=20, value=(1, 20)
    )
elif over_choice == "Powerplay (1–6)":
    over_range = (1, 6)
elif over_choice == "Middle Overs (7–15)":
    over_range = (7, 15)
elif over_choice == "Death Overs (16–20)":
    over_range = (16, 20)
else:
    over_range = (1, 20)

data = data[
    data["Season"].isin(selected_seasons)
    & data["Date"].dt.date.between(start_date, end_date)
    & data["Over"].between(over_range[0], over_range[1])
].copy()

innings_label = (
    "Batting Innings" if mode == "Batting" else "Bowling Innings"
)
innings_choice = st.sidebar.selectbox(
    innings_label,
    ["Any", "First Innings", "Second Innings"],
)
if innings_choice == "First Innings":
    data = data[data["Innings"] == 1]
elif innings_choice == "Second Innings":
    data = data[data["Innings"] == 2]

for label, column in [
    ("Team", "Team"),
    ("Opposition", "Opponent"),
    ("Venue", "Venue"),
]:
    if column in data.columns:
        choices = sorted(data[column].dropna().astype(str).unique())
        selected = st.sidebar.multiselect(label, choices)
        if selected:
            data = data[data[column].astype(str).isin(selected)]

if individual_player:
    data = data[data[player_column] == selected_player]
elif comparison_mode:
    data = data[data[player_column].isin(selected_comparison_players)]

if mode == "Batting":
    positions = sorted(
        int(value)
        for value in data["Batting Position"].dropna().unique()
    )
    selected_positions = st.sidebar.multiselect(
        "Batting Position", positions
    )
    if selected_positions:
        data = data[data["Batting Position"].isin(selected_positions)]

if not individual_player:
    team_result = st.sidebar.selectbox(
        "Team Result", ["All Results", "Team Won", "Team Lost"]
    )
    if team_result == "Team Won":
        data = data[data["Team"] == data["Match Winner"]]
    elif team_result == "Team Lost":
        data = data[
            data["Match Winner"].notna()
            & data["Match Winner"].ne("")
            & data["Team"].ne(data["Match Winner"])
        ]

if data.empty:
    st.info("No records match those filters.")
    st.stop()

if mode == "Batting":
    minimum_runs = st.sidebar.number_input(
        "Minimum Runs Scored", min_value=0, value=0, step=1
    )
    minimum_balls_faced = st.sidebar.number_input(
        "Minimum Balls Faced", min_value=0, value=0, step=1
    )
else:
    minimum_wickets = st.sidebar.number_input(
        "Minimum Wickets Taken", min_value=0, value=0, step=1
    )
    minimum_balls_bowled = st.sidebar.number_input(
        "Minimum Balls Bowled", min_value=0, value=0, step=1
    )

if individual_player:
    chart_metrics = (
        [
            "Runs Scored", "Batting Average", "Strike Rate",
            "Boundary-Ball %", "Dot-Ball %",
        ]
        if mode == "Batting"
        else [
            "Wickets", "Bowling Average", "Economy Rate",
            "Bowling Strike Rate", "Dot-Ball %",
        ]
    )
    selected_chart_metric = st.sidebar.selectbox(
        "Chart Metric", chart_metrics
    )
elif comparison_mode:
    if mode == "Batting":
        comparison_chart_metrics = [
            "Runs Scored",
            "Batting Average" if over_range == (1, 20) else "Runs per Dismissal",
            "Strike Rate",
            "Boundary-Ball %",
            "Dot-Ball %",
        ]
    else:
        comparison_chart_metrics = [
            "Wickets", "Bowling Average", "Economy Rate",
            "Bowling Strike Rate", "Dot-Ball %",
        ]
    selected_chart_metric = st.sidebar.selectbox(
        "Comparison Metric", comparison_chart_metrics
    )
elif mode == "Batting":
    selected_chart_metric = st.sidebar.selectbox(
        "Chart Metric",
        [
            "Runs Scored", "Batting Average", "Strike Rate",
            "Boundary-Ball %", "Dot-Ball %",
        ],
        index=1,
    )

group_columns = []
if not individual_player:
    group_columns.append(player_column)
if view == "Season-by-Season":
    group_columns.append("Season")
elif breakdown_column:
    group_columns.append(breakdown_column)
if individual_player and not group_columns:
    data["_Selected Player"] = selected_player
    group_columns.append("_Selected Player")

if mode == "Batting":
    table = (
        data.groupby(group_columns, as_index=False)
        .agg(
            Innings=("Innings Key", "nunique"),
            **{
                "Runs Scored": ("Runs Scored", "sum"),
                "Balls Faced": ("Balls Faced", "sum"),
                "Dismissals": ("Dismissals", "sum"),
                "4s": ("4s", "sum"),
                "6s": ("6s", "sum"),
                "Dot Balls": ("Dot Balls", "sum"),
            },
        )
    )

    table["Strike Rate"] = (
        100 * table["Runs Scored"]
        / table["Balls Faced"].replace(0, pd.NA)
    )
    table["Boundary-Ball %"] = (
        100 * (table["4s"] + table["6s"])
        / table["Balls Faced"].replace(0, pd.NA)
    )
    table["Dot-Ball %"] = (
        100 * table["Dot Balls"]
        / table["Balls Faced"].replace(0, pd.NA)
    )

    full_over_range = over_range == (1, 20)
    if full_over_range:
        table["Not Outs"] = table["Innings"] - table["Dismissals"]
        table["Batting Average"] = (
            table["Runs Scored"]
            / table["Dismissals"].replace(0, pd.NA)
        )
        innings_name = "Innings"
    else:
        table = table.rename(columns={"Innings": "Innings in Range"})
        table["Runs per Dismissal"] = (
            table["Runs Scored"]
            / table["Dismissals"].replace(0, pd.NA)
        )
        innings_name = "Innings in Range"

    table = table.rename(columns={player_column: "Player"})
    metrics = [
        innings_name, "Runs Scored", "Balls Faced", "Dismissals",
        "4s", "6s",
    ]
    if full_over_range:
        metrics += ["Not Outs", "Batting Average"]
    else:
        metrics += ["Runs per Dismissal"]
    metrics += ["Strike Rate", "Boundary-Ball %", "Dot-Ball %"]
    sort_column = "Runs Scored"

else:
    table = (
        data.groupby(group_columns, as_index=False)
        .agg(
            **{
                "Bowling Innings": ("Innings Key", "nunique"),
                "Runs Conceded": ("Runs Conceded", "sum"),
                "Balls Bowled": ("Balls Bowled", "sum"),
                "Wickets": ("Wickets", "sum"),
                "Dot Balls": ("Dot Balls", "sum"),
                    },
        )
    )

    table["Overs Bowled"] = table["Balls Bowled"].apply(
        lambda balls: f"{int(balls) // 6}.{int(balls) % 6}"
    )
    table["Bowling Average"] = (
        table["Runs Conceded"]
        / table["Wickets"].replace(0, pd.NA)
    )
    table["Economy Rate"] = (
        6 * table["Runs Conceded"]
        / table["Balls Bowled"].replace(0, pd.NA)
    )
    table["Bowling Strike Rate"] = (
        table["Balls Bowled"]
        / table["Wickets"].replace(0, pd.NA)
    )
    table["Dot-Ball %"] = (
        100 * table["Dot Balls"]
        / table["Balls Bowled"].replace(0, pd.NA)
    )

    table = table.rename(columns={player_column: "Player"})
    metrics = [
        "Bowling Innings", "Overs Bowled", "Balls Bowled",
        "Runs Conceded", "Wickets", "Bowling Average",
        "Economy Rate", "Bowling Strike Rate", "Dot-Ball %",
    ]
    sort_column = "Wickets"

if mode == "Batting":
    table = table[
        (table["Runs Scored"] >= minimum_runs)
        & (table["Balls Faced"] >= minimum_balls_faced)
    ]
else:
    table = table[
        (table["Wickets"] >= minimum_wickets)
        & (table["Balls Bowled"] >= minimum_balls_bowled)
    ]

if table.empty:
    st.info("No players meet the selected minimum thresholds.")
    st.stop()

table = table.sort_values(sort_column, ascending=False)

if view == "Season-by-Season":
    table = table.sort_values(["Season", sort_column], ascending=[False, False])

columns = []
if view == "Season-by-Season":
    columns.append("Season")
elif view == "Venue-by-Venue":
    columns.append("Venue")
elif view == "Opposition-by-Opposition":
    table = table.rename(columns={"Opponent": "Opposition"})
    columns.append("Opposition")
elif breakdown_column == "Batting Position":
    columns.append("Batting Position")
elif breakdown_column == "Bowler":
    columns.append("Bowler")
elif breakdown_column == "Batter":
    columns.append("Batter")
if not individual_player:
    columns.append("Player")
columns += metrics
table = table[columns].round(2)

if comparison_mode:
    st.subheader("Player Comparison")
elif individual_player:
    st.subheader(f"{selected_player} — {mode} performance")
elif mode == "Batting":
    st.subheader("Batting Leaderboard")
    st.caption(
        "Compare batters by runs, batting average, strike rate and other selected batting metrics."
    )
else:
    st.subheader("Bowling Leaderboard")
    st.caption(
        "Compare bowlers by wickets, bowling average, economy rate and other selected bowling metrics."
    )
rate_columns = [
    "Batting Average", "Runs per Dismissal", "Strike Rate",
    "Boundary-Ball %", "Dot-Ball %", "Bowling Average",
    "Economy Rate", "Bowling Strike Rate",
]
formatters = {
    column: "{:.2f}"
    for column in rate_columns
    if column in table.columns
}
display_table = table
if mode == "Bowling" and "Bowling Average" in table.columns:
    display_table = table.copy()
    display_table["Bowling Average"] = display_table["Bowling Average"].map(
        lambda value: "N/A" if pd.isna(value) else f"{value:.2f}"
    )
display_formatters = {
    column: formatter
    for column, formatter in formatters.items()
    if not (mode == "Bowling" and column == "Bowling Average")
}
if view in ("Bowler-by-Bowler", "Batter-by-Batter"):
    st.dataframe(
        display_table,
        use_container_width=True,
        hide_index=True,
    )
else:
    st.dataframe(
        display_table.style.format(display_formatters, na_rep="—"),
        use_container_width=True,
        hide_index=True,
    )
st.download_button(
    "Download table as CSV",
    data=table.to_csv(
        index=False, float_format="%.2f"
    ).encode("utf-8"),
    file_name=f"ipl_{mode.lower()}_stats.csv",
    mime="text/csv",
)

if individual_player:
    def aggregate_chart(source_data, dimension):
        if mode == "Batting":
            chart_data = source_data.groupby(dimension, as_index=False).agg(
                **{
                    "Runs Scored": ("Runs Scored", "sum"),
                    "Balls Faced": ("Balls Faced", "sum"),
                    "Dismissals": ("Dismissals", "sum"),
                    "4s": ("4s", "sum"),
                    "6s": ("6s", "sum"),
                    "Dot Balls": ("Dot Balls", "sum"),
                }
            )
            chart_data["Batting Average"] = (
                chart_data["Runs Scored"]
                / chart_data["Dismissals"].replace(0, pd.NA)
            )
            chart_data["Strike Rate"] = (
                100 * chart_data["Runs Scored"]
                / chart_data["Balls Faced"].replace(0, pd.NA)
            )
            chart_data["Boundary-Ball %"] = (
                100 * (chart_data["4s"] + chart_data["6s"])
                / chart_data["Balls Faced"].replace(0, pd.NA)
            )
            chart_data["Dot-Ball %"] = (
                100 * chart_data["Dot Balls"]
                / chart_data["Balls Faced"].replace(0, pd.NA)
            )
        else:
            chart_data = source_data.groupby(dimension, as_index=False).agg(
                **{
                    "Wickets": ("Wickets", "sum"),
                    "Runs Conceded": ("Runs Conceded", "sum"),
                    "Balls Bowled": ("Balls Bowled", "sum"),
                    "Dot Balls": ("Dot Balls", "sum"),
                }
            )
            chart_data["Bowling Average"] = (
                chart_data["Runs Conceded"]
                / chart_data["Wickets"].replace(0, pd.NA)
            )
            chart_data["Economy Rate"] = (
                6 * chart_data["Runs Conceded"]
                / chart_data["Balls Bowled"].replace(0, pd.NA)
            )
            chart_data["Bowling Strike Rate"] = (
                chart_data["Balls Bowled"]
                / chart_data["Wickets"].replace(0, pd.NA)
            )
            chart_data["Dot-Ball %"] = (
                100 * chart_data["Dot Balls"]
                / chart_data["Balls Bowled"].replace(0, pd.NA)
            )
        return chart_data

    seasonal_chart = aggregate_chart(data, "Season").sort_values(
        "Season", key=lambda values: values.map(season_start)
    )
    phase_data = data.copy()
    phase_data["Phase"] = phase_data["Over"].map(
        lambda over: "Powerplay" if over <= 6
        else "Middle Overs" if over <= 15
        else "Death Overs"
    )
    phase_chart = aggregate_chart(phase_data, "Phase")
    phase_order = ["Powerplay", "Middle Overs", "Death Overs"]
    phase_chart["Phase"] = pd.Categorical(
        phase_chart["Phase"], categories=phase_order, ordered=True
    )
    phase_chart = phase_chart.sort_values("Phase")

    st.subheader(f"{selected_chart_metric} — Season-by-Season")
    st.line_chart(
        seasonal_chart.set_index("Season")[[selected_chart_metric]],
        y_label=selected_chart_metric,
    )
    st.subheader(f"{selected_chart_metric} — By Phase")
    st.bar_chart(
        phase_chart.set_index("Phase")[[selected_chart_metric]],
        y_label=selected_chart_metric,
    )

    innings_chart = aggregate_chart(data, "Innings")
    if mode == "Batting":
        innings_labels = {1: "Batting First", 2: "Chasing"}
        innings_order = ["Batting First", "Chasing"]
        innings_title = "Batting First vs Chasing"
    else:
        innings_labels = {1: "Bowling First", 2: "Defending a Target"}
        innings_order = ["Bowling First", "Defending a Target"]
        innings_title = "Bowling First vs Defending a Target"
    innings_chart["Innings Context"] = innings_chart["Innings"].map(innings_labels)
    innings_chart["Innings Context"] = pd.Categorical(
        innings_chart["Innings Context"], categories=innings_order, ordered=True
    )
    innings_chart = innings_chart.sort_values("Innings Context")
    st.subheader(f"{selected_chart_metric} — {innings_title}")
    st.bar_chart(
        innings_chart.set_index("Innings Context")[[selected_chart_metric]],
        y_label=selected_chart_metric,
    )

    if "Match Winner" in data.columns:
        result_data = data[
            data["Match Winner"].notna() & data["Match Winner"].ne("")
        ].copy()
        result_data["Team Result"] = "Team Lost"
        result_data.loc[
            result_data["Team"] == result_data["Match Winner"], "Team Result"
        ] = "Team Won"
        result_chart = aggregate_chart(result_data, "Team Result")
        result_order = ["Team Won", "Team Lost"]
        result_chart["Team Result"] = pd.Categorical(
            result_chart["Team Result"], categories=result_order, ordered=True
        )
        result_chart = result_chart.sort_values("Team Result")
        st.subheader(f"{selected_chart_metric} — Performance by Match Result")
        st.bar_chart(
            result_chart.set_index("Team Result")[[selected_chart_metric]],
            y_label=selected_chart_metric,
        )

    for dimension, chart_title in [
        ("Venue", "Performance by Venue"),
        ("Opponent", "Performance by Opposition"),
    ]:
        if dimension in data.columns:
            dimension_chart = aggregate_chart(data, dimension)
            dimension_chart = dimension_chart.sort_values(
                selected_chart_metric, ascending=False, na_position="last"
            )
            st.subheader(f"{selected_chart_metric} — {chart_title}")
            st.bar_chart(
                dimension_chart.set_index(dimension)[[selected_chart_metric]],
                y_label=selected_chart_metric,
            )

    if (
        mode == "Batting"
        and "Batting Position" in data.columns
    ):
        position_chart = aggregate_chart(data, "Batting Position").sort_values(
            "Batting Position"
        )
        if not position_chart.empty:
            st.subheader(f"{selected_chart_metric} — Performance by Batting Position")
            st.bar_chart(
                position_chart.set_index("Batting Position")[[selected_chart_metric]],
                y_label=selected_chart_metric,
            )
    if mode == "Batting":
        type_source = pd.read_csv(
            Path(__file__).with_name("ipl_player_matchups_by_over.csv")
        )
        type_source = apply_player_classification_filter(
            type_source, "Batting", player_classification
        )
        type_source = type_source[type_source["Batter"] == selected_player]
        eligible_rows = set(
            zip(
                data["Innings Key"].astype(str),
                data["Over"].astype(str),
                data["Batter"].astype(str),
            )
        )
        type_source_keys = pd.Series(
            list(
                zip(
                    type_source["Innings Key"].astype(str),
                    type_source["Over"].astype(str),
                    type_source["Batter"].astype(str),
                )
            ),
            index=type_source.index,
        )
        type_source = type_source[type_source_keys.isin(eligible_rows)].copy()
        type_source["Bowling Type"] = type_source["Bowler"].map(
            lambda player: PLAYER_CLASSIFICATIONS.get(str(player), (None, None))[1]
        ).fillna("Unclassified")
        if selected_bowling_types:
            type_source = type_source[
                type_source["Bowling Type"].isin(selected_bowling_types)
            ]
        type_chart = aggregate_chart(type_source, "Bowling Type")
        type_order = ["Pace", "Spin", "Mixed", "Unclassified"]
        type_chart["Bowling Type"] = pd.Categorical(
            type_chart["Bowling Type"], categories=type_order, ordered=True
        )
        type_chart = type_chart.sort_values("Bowling Type")
        if not type_chart.empty:
            st.subheader("Bowling Type")
            st.bar_chart(
                type_chart.set_index("Bowling Type")[[selected_chart_metric]],
                y_label=selected_chart_metric,
            )
    st.subheader("Recent Match Performance")
    recent_controls = st.columns(2)
    recent_match_window = recent_controls[0].selectbox(
        "Recent Match Window",
        [5, 10],
        index=1,
        format_func=lambda count: f"Last {count} Matches",
    )

    recent_group_columns = ["Match", "Date"]
    if mode == "Batting":
        recent_form = data.groupby(
            recent_group_columns, as_index=False
        ).agg(
            Opposition=("Opponent", "first"),
            Innings=("Innings Key", "nunique"),
            **{
                "Runs Scored": ("Runs Scored", "sum"),
                "Balls Faced": ("Balls Faced", "sum"),
                "Dismissals": ("Dismissals", "sum"),
                "4s": ("4s", "sum"),
                "6s": ("6s", "sum"),
                "Dot Balls": ("Dot Balls", "sum"),
            },
        )
        recent_form["Strike Rate"] = (
            100 * recent_form["Runs Scored"]
            / recent_form["Balls Faced"].replace(0, pd.NA)
        )
        recent_form["Boundary-Ball %"] = (
            100 * (recent_form["4s"] + recent_form["6s"])
            / recent_form["Balls Faced"].replace(0, pd.NA)
        )
        recent_form["Dot-Ball %"] = (
            100 * recent_form["Dot Balls"]
            / recent_form["Balls Faced"].replace(0, pd.NA)
        )
        recent_metric_options = [
            "Runs Scored", "Strike Rate", "Balls Faced",
            "Boundary-Ball %", "Dot-Ball %",
        ]
        recent_display_columns = [
            "Match Date", "Opposition", "Innings", "Runs Scored",
            "Balls Faced", "Dismissals", "Strike Rate", "4s", "6s",
            "Boundary-Ball %", "Dot-Ball %",
        ]
    else:
        recent_form = data.groupby(
            recent_group_columns, as_index=False
        ).agg(
            Opposition=("Opponent", "first"),
            **{
                "Bowling Innings": ("Innings Key", "nunique"),
                "Runs Conceded": ("Runs Conceded", "sum"),
                "Balls Bowled": ("Balls Bowled", "sum"),
                "Wickets": ("Wickets", "sum"),
                "Dot Balls": ("Dot Balls", "sum"),
            },
        )
        recent_form["Overs Bowled"] = recent_form["Balls Bowled"].apply(
            lambda balls: f"{int(balls) // 6}.{int(balls) % 6}"
        )
        recent_form["Bowling Average"] = (
            recent_form["Runs Conceded"]
            / recent_form["Wickets"].replace(0, pd.NA)
        )
        recent_form["Economy Rate"] = (
            6 * recent_form["Runs Conceded"]
            / recent_form["Balls Bowled"].replace(0, pd.NA)
        )
        recent_form["Bowling Strike Rate"] = (
            recent_form["Balls Bowled"]
            / recent_form["Wickets"].replace(0, pd.NA)
        )
        recent_form["Dot-Ball %"] = (
            100 * recent_form["Dot Balls"]
            / recent_form["Balls Bowled"].replace(0, pd.NA)
        )
        recent_metric_options = [
            "Wickets", "Economy Rate", "Bowling Average",
            "Bowling Strike Rate", "Dot-Ball %", "Runs Conceded",
        ]
        recent_display_columns = [
            "Match Date", "Opposition", "Bowling Innings", "Overs Bowled",
            "Runs Conceded", "Wickets", "Bowling Average", "Economy Rate",
            "Bowling Strike Rate", "Dot-Ball %",
        ]

    selected_recent_metric = recent_controls[1].selectbox(
        "Recent Match Metric", recent_metric_options
    )
    recent_form = recent_form.sort_values(
        ["Date", "Match"], ascending=[False, False]
    ).head(recent_match_window)
    recent_form["Match Display"] = (
        recent_form["Date"].dt.strftime("%b %d, %Y")
        + " vs "
        + recent_form["Opposition"].astype(str)
    )
    duplicate_labels = recent_form["Match Display"].duplicated(keep=False)
    recent_form.loc[duplicate_labels, "Match Display"] += (
        " (Match " + recent_form.loc[duplicate_labels, "Match"].astype(str) + ")"
    )
    recent_chart = recent_form.sort_values(["Date", "Match"])
    st.bar_chart(
        recent_chart.set_index("Match Display")[[selected_recent_metric]],
        y_label=selected_recent_metric,
    )

    recent_table = recent_form.rename(columns={"Date": "Match Date"})
    recent_table = recent_table[recent_display_columns].copy()
    recent_table["Match Date"] = recent_table["Match Date"].dt.strftime("%Y-%m-%d")
    if "Bowling Average" in recent_table.columns:
        recent_table["Bowling Average"] = recent_table["Bowling Average"].map(
            lambda value: "N/A" if pd.isna(value) else f"{value:.2f}"
        )
    recent_formatters = {
        column: "{:.2f}"
        for column in [
            "Strike Rate", "Boundary-Ball %", "Dot-Ball %",
            "Bowling Average", "Economy Rate", "Bowling Strike Rate",
        ]
        if column in recent_table.columns
        and not (column == "Bowling Average" and mode == "Bowling")
    }
    st.dataframe(
        recent_table.style.format(recent_formatters, na_rep="—"),
        use_container_width=True,
        hide_index=True,
    )
elif comparison_mode:
    st.subheader(f"{selected_chart_metric} — Player Comparison")
    chart_dimensions = [
        column
        for column in [
            "Season", "Venue", "Opposition", "Bowler", "Batter",
            "Batting Position",
        ]
        if column in table.columns
    ]
    if chart_dimensions:
        chart_dimension = chart_dimensions[0]
        comparison_chart = table.pivot(
            index=chart_dimension,
            columns="Player",
            values=selected_chart_metric,
        )
        if chart_dimension == "Season":
            comparison_chart = comparison_chart.sort_index(
                key=lambda values: values.map(season_start)
            )
    else:
        comparison_chart = table.set_index("Player")[[selected_chart_metric]]
    st.bar_chart(comparison_chart, y_label=selected_chart_metric)
elif (
    mode == "Batting"
    and "Batting Position" in data.columns
):
    qualified_players = set(table["Player"].dropna().astype(str))
    position_source = data[data["Batter"].astype(str).isin(qualified_players)]
    if view == "Position-by-Position":
        qualified_player_positions = set(
            zip(
                table["Player"].astype(str),
                table["Batting Position"].astype(str),
            )
        )
        data_position_keys = pd.Series(
            list(
                zip(
                    data["Batter"].astype(str),
                    data["Batting Position"].astype(str),
                )
            ),
            index=data.index,
        )
        position_source = data[data_position_keys.isin(qualified_player_positions)]
    position_chart = position_source.groupby(
        "Batting Position", as_index=False
    ).agg(
        **{
            "Runs Scored": ("Runs Scored", "sum"),
            "Balls Faced": ("Balls Faced", "sum"),
            "Dismissals": ("Dismissals", "sum"),
            "4s": ("4s", "sum"),
            "6s": ("6s", "sum"),
            "Dot Balls": ("Dot Balls", "sum"),
        }
    )
    position_chart["Batting Average"] = (
        position_chart["Runs Scored"]
        / position_chart["Dismissals"].replace(0, pd.NA)
    )
    position_chart["Strike Rate"] = (
        100 * position_chart["Runs Scored"]
        / position_chart["Balls Faced"].replace(0, pd.NA)
    )
    position_chart["Boundary-Ball %"] = (
        100 * (position_chart["4s"] + position_chart["6s"])
        / position_chart["Balls Faced"].replace(0, pd.NA)
    )
    position_chart["Dot-Ball %"] = (
        100 * position_chart["Dot Balls"]
        / position_chart["Balls Faced"].replace(0, pd.NA)
    )
    position_chart = position_chart.sort_values("Batting Position")

