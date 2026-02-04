"""
ingest.py - Knowledge Ingestion Script
Embeds sample enterprise knowledge and stores in Pinecone vector database.
"""

import os

from dotenv import load_dotenv
from pinecone import Pinecone, ServerlessSpec
from sentence_transformers import SentenceTransformer

# Load environment variables
load_dotenv()

# Configuration
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = "jarvis-knowledge"
EMBEDDING_MODEL = "all-MiniLM-L6-v2"
EMBEDDING_DIMENSION = 384

# Sample enterprise knowledge base
KNOWLEDGE_BASE = [
    {
        "id": "kb-001",
        "text": "Our company offers three subscription tiers: Starter at $29/month for small teams up to 5 users, Professional at $99/month for teams up to 25 users with advanced analytics, and Enterprise at custom pricing for unlimited users with dedicated support and SLA guarantees.",
        "metadata": {"category": "pricing", "source": "sales"}
    },
    {
        "id": "kb-002",
        "text": "To reset your password, click on 'Forgot Password' on the login page, enter your registered email address, and follow the link sent to your inbox. The reset link expires in 24 hours. If you don't receive the email, check your spam folder or contact support@company.com.",
        "metadata": {"category": "support", "source": "helpdesk"}
    },
    {
        "id": "kb-003",
        "text": "Our platform integrates with popular tools including Slack, Microsoft Teams, Salesforce, HubSpot, Jira, and Zapier. API access is available on Professional and Enterprise plans. Documentation for API integration is available at docs.company.com/api.",
        "metadata": {"category": "integrations", "source": "technical"}
    },
    {
        "id": "kb-004",
        "text": "Data security is our top priority. We use AES-256 encryption for data at rest, TLS 1.3 for data in transit, and are SOC 2 Type II certified. We perform regular penetration testing and maintain 99.9% uptime SLA for Enterprise customers.",
        "metadata": {"category": "security", "source": "compliance"}
    },
    {
        "id": "kb-005",
        "text": "Our refund policy allows full refunds within 30 days of purchase for annual subscriptions. Monthly subscriptions can be cancelled anytime with no refund for the current billing period. Enterprise contracts follow custom terms outlined in the service agreement.",
        "metadata": {"category": "billing", "source": "finance"}
    },
    {
        "id": "kb-006",
        "text": "To invite team members, go to Settings > Team Management > Invite Users. Enter their email addresses and select their role (Admin, Editor, or Viewer). Invited users will receive an email with instructions to join your workspace within 7 days.",
        "metadata": {"category": "onboarding", "source": "helpdesk"}
    }
]


def initialize_pinecone():
    """Initialize Pinecone client and create index if not exists."""
    pc = Pinecone(api_key=PINECONE_API_KEY)
    
    # Check if index exists
    existing_indexes = [index.name for index in pc.list_indexes()]
    
    if PINECONE_INDEX_NAME not in existing_indexes:
        print(f"Creating index '{PINECONE_INDEX_NAME}'...")
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=EMBEDDING_DIMENSION,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region="us-east-1"
            )
        )
        print("Index created successfully!")
    else:
        print(f"Index '{PINECONE_INDEX_NAME}' already exists.")
    
    return pc.Index(PINECONE_INDEX_NAME)


def embed_and_store(index, model):
    """Embed knowledge entries and store in Pinecone."""
    print("\nEmbedding knowledge entries...")
    
    vectors = []
    for entry in KNOWLEDGE_BASE:
        # Generate embedding
        embedding = model.encode(entry["text"]).tolist()
        
        # Prepare vector for upsert
        vectors.append({
            "id": entry["id"],
            "values": embedding,
            "metadata": {
                **entry["metadata"],
                "text": entry["text"]
            }
        })
        print(f"  ✓ Embedded: {entry['id']} ({entry['metadata']['category']})")
    
    # Upsert vectors to Pinecone
    print("\nUpserting vectors to Pinecone...")
    index.upsert(vectors=vectors)
    print(f"Successfully stored {len(vectors)} knowledge entries!")


def main():
    """Main ingestion pipeline."""
    print("=" * 50)
    print("Jarvis Knowledge Ingestion Pipeline")
    print("=" * 50)
    
    # Validate API key
    if not PINECONE_API_KEY:
        print("ERROR: PINECONE_API_KEY environment variable not set!")
        print("Please create a .env file with: PINECONE_API_KEY=your_key_here")
        return
    
    # Load embedding model
    print("\nLoading embedding model...")
    model = SentenceTransformer(EMBEDDING_MODEL)
    print(f"Model loaded: {EMBEDDING_MODEL}")
    
    # Initialize Pinecone
    print("\nConnecting to Pinecone...")
    index = initialize_pinecone()
    
    # Embed and store knowledge
    embed_and_store(index, model)
    
    print("\n" + "=" * 50)
    print("Ingestion complete! Knowledge base is ready.")
    print("=" * 50)


if __name__ == "__main__":
    main()
