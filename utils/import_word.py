import docx
import re
from database.db_manager import db

def import_from_docx(file_path):
    print(f"Starting import from {file_path}...")
    try:
        doc = docx.Document(file_path)
        count = 0
        current_category = "General"
        
        # Latin word pattern (common in medical lists)
        latin_pattern = r'[a-zA-Zāēīōūăĕĭŏŭ\u0304\u0306]{2,}'

        for p in doc.paragraphs:
            text = p.text.strip()
            if not text or len(text) < 3: continue
                
            # Category headers
            if len(text) == 1 and text.isupper():
                current_category = text
                continue
                
            # Split by any dash or hyphen
            parts = re.split(r' \s*[-–—]\s* ', text, 1)
            
            if len(parts) == 2:
                side_a = parts[0].strip()
                side_b = parts[1].strip()
                
                # Detect format: A-Latin or B-Latin?
                # Usually Latin terms have specific characters or patterns
                is_a_latin = bool(re.match(r'^[a-zA-Zāēīōūăĕĭŏŭ\u0304\u0306]', side_a))
                
                if is_a_latin:
                    term_lat_raw = side_a
                    term_uz_raw = side_b
                else:
                    term_lat_raw = side_b
                    term_uz_raw = side_a

                # Clean Latin term
                lat_match = re.search(latin_pattern, term_lat_raw)
                term_latin = lat_match.group(0).lower() if lat_match else term_lat_raw.split(',')[0].strip().lower()
                
                # Clean Uzbek term (take first meaning)
                term_uzbek = term_uz_raw.split(',')[0].split(';')[0].strip().lower()
                
                success = db.add_term(
                    term_lat=term_latin,
                    term_uz=term_uzbek,
                    definition=text, # Save full original text as definition
                    etymology="",
                    clinical="",
                    pronunciation="",
                    category=current_category
                )
                if success:
                    count += 1
                    if count % 100 == 0:
                        print(f"Processed {count} terms...")
                            
        print(f"Success! Imported {count} terms from {file_path}")
        return count
    except Exception as e:
        print(f"Error during import: {e}")
        return 0

if __name__ == "__main__":
    import sys
    file = sys.argv[1] if len(sys.argv) > 1 else "database/vocabulary/dict2019.docx"
    import_from_docx(file)
