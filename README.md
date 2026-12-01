# DormSweetDorm
Find Your Safe Space Near Campus.

## Features Implemented (Phase 2)
- **Account Feature:** Registration, Login, Role-based Dashboards, Profile Management.
- **Core Feature (Property Management):** Landlords can Create, Read, Update, and Delete boarding houses and rooms. Includes dynamic UI and data persistence.
- **Student Search Engine:** Students can filter available rooms by keyword, barangay, max price, and specific amenities.

## Setup Steps (Mac/Linux)
1. Clone the repository: `git clone https://github.com/shanttop/DormSweetDorm-Siton-Kishanta-Liz-G08.git`
2. Create a virtual environment: `python3 -m venv venv`
3. Activate the environment: `source venv/bin/activate`
4. Install dependencies: `pip install -r requirements.txt`
5. Create a `.env` file in the root directory and add your Supabase credentials:
   ```env
   SECRET_KEY=your_django_secret_key
   DEBUG=True
   DB_NAME=postgres
   DB_USER=postgres.your_project_id
   DB_PASSWORD=your_supabase_password
   DB_HOST=aws-0-your-region.pooler.supabase.com
   DB_PORT=5432