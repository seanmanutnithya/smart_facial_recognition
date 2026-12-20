import re
from datetime import time
from io import BytesIO


class PDFScheduleParser:
    """
    Parses timetables/schedules from PDF documents or text content.
    Extracts weekday, time range, subject code/name, and room.
    """

    WEEKDAY_MAP = {
        "monday": 1, "mon": 1, "lundi": 1, "ច័ន្ទ": 1,
        "tuesday": 2, "tue": 2, "mardi": 2, "អង្គារ": 2,
        "wednesday": 3, "wed": 3, "mercredi": 3, "ពុធ": 3,
        "thursday": 4, "thu": 4, "jeudi": 4, "ព្រហស្បតិ៍": 4,
        "friday": 5, "fri": 5, "vendredi": 5, "សុក្រ": 5,
        "saturday": 6, "sat": 6, "samedi": 6, "សៅរ៍": 6,
        "sunday": 7, "sun": 7, "dimanche": 7, "អាទិត្យ": 7,
    }

    @classmethod
    def extract_text_from_pdf(cls, pdf_bytes: bytes) -> str:
        """Extract plain text from PDF bytes."""
        try:
            import pypdf
            reader = pypdf.PdfReader(BytesIO(pdf_bytes))
            text = "\n".join([page.extract_text() or "" for page in reader.pages])
            if text.strip():
                return text
        except Exception:
            pass

        # Fallback stream string extraction
        lines = []
        for line in pdf_bytes.splitlines():
            cleaned = "".join(chr(b) for b in line if 32 <= b <= 126 or b in (9, 10, 13))
            if cleaned.strip():
                lines.append(cleaned)
        return "\n".join(lines)

    @classmethod
    def parse_schedule_entries(cls, text: str) -> list[dict]:
        """
        Parse extracted text into schedule dicts:
        [{weekday: int, start_time: time, end_time: time, subject_name: str, room: str}]
        """
        entries = []
        lines = text.split("\n")
        current_weekday = 1

        time_pattern = re.compile(
            r'(\d{1,2})(?::(\d{2}))?\s*(am|pm)?\s*[-–—to]+\s*(\d{1,2})(?::(\d{2}))?\s*(am|pm)?',
            re.IGNORECASE
        )

        for line in lines:
            line_str = line.strip()
            if not line_str:
                continue

            # Check for weekday header
            for day_name, day_num in cls.WEEKDAY_MAP.items():
                if day_name in line_str.lower():
                    current_weekday = day_num
                    break

            # Match time line
            match = time_pattern.search(line_str)
            if match:
                sh, sm, sampm, eh, em, eampm = match.groups()
                sh = int(sh)
                sm = int(sm) if sm else 0
                eh = int(eh)
                em = int(em) if em else 0

                if sampm and sampm.lower() == "pm" and sh < 12:
                    sh += 12
                if eampm and eampm.lower() == "pm" and eh < 12:
                    eh += 12

                if not eampm and not sampm and eh < sh:
                    eh += 12

                start_t = time(min(23, sh), min(59, sm))
                end_t = time(min(23, eh), min(59, em))

                remaining = time_pattern.sub('', line_str).strip(' :-|,\t')

                room_match = re.search(r'\b([A-Z]\d{3,4}|Room\s*\d+|Lab\s*\d+|R\d{3})\b', remaining, re.IGNORECASE)
                room = room_match.group(0) if room_match else "Room 101"

                if room_match:
                    subject = remaining.replace(room_match.group(0), '').strip(' :-|,\t')
                else:
                    subject = remaining

                if not subject:
                    subject = "General Course"

                entries.append({
                    "weekday": current_weekday,
                    "start_time": start_t,
                    "end_time": end_t,
                    "subject_name": subject,
                    "room": room,
                })

        return entries
