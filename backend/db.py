from sqlalchemy import create_engine

# Database Configuration
DATABASE_URL = "postgresql://postgres:123456@localhost:5432/bengkel_db"

# Google OAuth Configuration
GOOGLE_CLIENT_ID = "711011319246-8avfec3ucl9utgaqqj58l69gpg4tu12n.apps.googleusercontent.com"

# Create engine
engine = create_engine(DATABASE_URL)