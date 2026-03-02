import requests
from bs4 import BeautifulSoup
import re

def get_bruinwalk(prof_name, course_input):
    search_url = f"https://www.bruinwalk.com/search/?category=professors&q={prof_name.replace(' ', '+')}"
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
    
    try:
        response = requests.get(search_url, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find the first 'see-more' link in the search results
        search_result = soup.find('a', class_='see-more', href=re.compile(r'/professors/'))
        
        if not search_result:
            return None
        
        profile_url = "https://www.bruinwalk.com" + search_result['href']
        
        # Scrape the profile page
        profile_resp = requests.get(profile_url, headers=headers)
        profile_soup = BeautifulSoup(profile_resp.text, 'html.parser')
        
        num_match = re.search(r'\d+[a-zA-Z]*', str(course_input))
        if not num_match:
            return None
            
        target_number = num_match.group().lower() 
        course_link_href = None
        
        # Scan all links to find the right course URL
        for a_tag in profile_soup.find_all('a', href=True):
            link_href = a_tag['href']
            path_parts = [p for p in link_href.strip('/').split('/') if p]
            
            if len(path_parts) >= 3 and path_parts[0] == 'professors':
                course_slug = path_parts[2]
                slug_num_match = re.search(r'\d+[a-zA-Z]*', course_slug)
                
                if slug_num_match and slug_num_match.group().lower() == target_number:
                    course_link_href = link_href
                    break
        
        if not course_link_href:
            return None

        # Scrape the specific course page
        course_url = "https://www.bruinwalk.com" + course_link_href
        course_resp = requests.get(course_url, headers=headers)
        course_soup = BeautifulSoup(course_resp.text, 'html.parser')
        
        # Extract ALL visible text from the page
        page_text = course_soup.get_text(separator=' ')
        
        bruinwalk = {
            "easiness": 0.0,
            "clarity": 0.0,
            "workload": 0.0,
            "helpfulness": 0.0
        }
        
        # Use Regex to ignore newlines and icons between the text and the number
        metrics_to_find = ["Easiness", "Clarity", "Workload", "Helpfulness"]
        for metric in metrics_to_find:
            # [^\d]* means "skip anything that isn't a number until you hit the decimal"
            match = re.search(rf'{metric}[^\d]*(\d\.\d)', page_text, re.IGNORECASE)
            if match:
                # Convert string "3.2" to float 3.2, divide by 5, and round to 2 decimal places
                scraped_val = float(match.group(1))
                bruinwalk[metric.lower()] = round(scraped_val / 5.0, 2)
                
        return bruinwalk

    except Exception:
        return None

if __name__ == "__main__":
    name_input = input("Enter Professor Name: ")
    course_input = input("Enter Course Number: ")
    
    bruinwalk_dict = get_course_specific_metrics(name_input, course_input)
    
    # Print ONLY the exact dictionary format requested with float values
    if bruinwalk_dict:
        print("bruinwalk = {")
        print(f'        "easiness": {bruinwalk_dict["easiness"]},')
        print(f'        "clarity": {bruinwalk_dict["clarity"]},')
        print(f'        "workload": {bruinwalk_dict["workload"]},')
        print(f'        "helpfulness": {bruinwalk_dict["helpfulness"]}')
        print("    }")