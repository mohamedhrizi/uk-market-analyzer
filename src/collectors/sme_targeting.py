# UK SME Categories and Search Patterns
UK_SME_CATEGORIES = {
    'professional_services': [
        'accountant', 'solicitor', 'lawyer', 'consultant', 
        'financial advisor', 'tax advisor', 'business advisor'
    ],
    'local_services': [
        'plumber', 'electrician', 'builder', 'decorator',
        'gardener', 'cleaner', 'carpenter'
    ],
    'retail': [
        'independent shop', 'local store', 'family business',
        'boutique', 'specialist shop'
    ],
    'hospitality': [
        'restaurant', 'cafe', 'pub', 'hotel', 
        'bed and breakfast', 'guesthouse'
    ],
    'creative': [
        'marketing agency', 'design studio', 'web designer',
        'photographer', 'advertising agency'
    ],
    'health': [
        'dentist', 'optician', 'physio', 'clinic',
        'private doctor', 'therapist'
    ]
}

# Big Tech/Corporate Patterns to Exclude
CORPORATE_PATTERNS = [
    'amazon', 'google', 'microsoft', 'apple', 'facebook', 'meta',
    'linkedin', 'github', 'atlassian', 'salesforce', 'oracle',
    'adobe', 'shopify', 'stripe', 'paypal', 'sage', 'xero',
    'quickbooks', 'monday', 'asana', 'slack', 'zoom', 'hubspot'
]

# Location Qualifiers
UK_LOCATIONS = [
    'manchester', 'birmingham', 'leeds', 'liverpool', 'bristol',
    'nottingham', 'sheffield', 'glasgow', 'edinburgh', 'cardiff'
]

def generate_sme_queries():
    """Generate targeted queries for UK SMEs"""
    queries = []
    
    # Category-based queries
    for category, terms in UK_SME_CATEGORIES.items():
        for term in terms:
            base_query = f'site:.co.uk "{term}"'
            queries.extend([
                f'{base_query} "contact us"',
                f'{base_query} "about us" -corporate',
                f'{base_query} independent local'
            ])
    
    # Location-based queries
    for location in UK_LOCATIONS:
        queries.extend([
            f'site:.co.uk "independent business" {location}',
            f'site:.co.uk "family owned" {location}',
            f'site:.co.uk "established" "contact us" {location}'
        ])
    
    # Generic SME queries
    generic_queries = [
        'site:.co.uk "independent consultancy" -corporate',
        'site:.co.uk "family owned business" -chain',
        'site:.co.uk "local business directory" -franchise',
        'site:.co.uk "established since" "contact us" -corporate',
        'site:.co.uk "small business" "meet the team"'
    ]
    queries.extend(generic_queries)
    
    return queries
