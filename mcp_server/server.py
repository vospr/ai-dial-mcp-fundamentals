from pathlib import Path

from mcp.server.fastmcp import FastMCP

from models.user_info import UserSearchRequest, UserCreate, UserUpdate
from user_client import UserClient

#TODO:
# 1. Create instance of FastMCP as `mcp` (or another name if you wish) with:
#       - name is "users-management-mcp-server",
#       - host is "0.0.0.0",
#       - port is 8005,
# 2. Create UserClient

# Create FastMCP instance
mcp = FastMCP(
    name="users-management-mcp-server",
    host="0.0.0.0",
    port=8005
)

# Create UserClient
user_client = UserClient()


# ==================== TOOLS ====================
#TODO:
# You need to add all the tools here. You will need to create 5 async methods and mark them as @mcp.tool() (if you
# named FastMCP not as `mcp` then use the name that you have used). All tools return `str`.
# Don't forget about tool description, it will LLM to identify when some particular tool should be used.
# https://gofastmcp.com/servers/tools
# ---
# Tools:
# 1. `get_user_by_id`:-
# 2. `delete_user`:-
# 3. `search_user`:-
# 4. `add_user`:-
# 5. `update_user`:-

@mcp.tool()
async def get_user_by_id(user_id: int) -> str:
    """
    Retrieves full user information by user ID.
    
    Args:
        user_id: The unique identifier of the user to retrieve
        
    Returns:
        Formatted string with complete user profile including personal details,
        contact information, address, employment, and financial data
    """
    return await user_client.get_user(user_id)


@mcp.tool()
async def delete_user(user_id: int) -> str:
    """
    Permanently deletes a user from the system by user ID.
    
    Args:
        user_id: The unique identifier of the user to delete
        
    Returns:
        Confirmation message of successful deletion
        
    Warning:
        This operation is irreversible. Use with caution.
    """
    return await user_client.delete_user(user_id)


@mcp.tool()
async def search_user(request: UserSearchRequest) -> str:
    """
    Searches for users based on various criteria. All parameters are optional
    and can be combined for more specific searches. Supports partial matching.
    
    Args:
        request: Search criteria including:
            - name: First name (partial matching, case-insensitive)
            - surname: Last name (partial matching, case-insensitive)
            - email: Email address (partial matching, case-insensitive)
            - gender: Gender filter (exact match)
            
    Returns:
        Formatted list of all matching users with their complete profiles
        
    Examples:
        - Search by name: {"name": "John"}
        - Search by email domain: {"email": "gmail"}
        - Combined search: {"name": "John", "gender": "male"}
    """
    return await user_client.search_users(
        name=request.name,
        surname=request.surname,
        email=request.email,
        gender=request.gender
    )


@mcp.tool()
async def add_user(user: UserCreate) -> str:
    """
    Creates a new user profile in the system.
    
    Args:
        user: Complete user information including:
            Required:
                - name: First name (2-50 characters)
                - surname: Last name (2-50 characters)
                - email: Unique email address
                - about_me: Biography/description
            Optional:
                - phone: Contact number
                - date_of_birth: YYYY-MM-DD format
                - address: Complete address object
                - gender: Gender identifier
                - company: Employer name
                - salary: Annual salary
                - credit_card: Payment information
                
    Returns:
        Confirmation message with the newly created user's ID
        
    Note:
        Email must be unique in the system
    """
    return await user_client.add_user(user)


@mcp.tool()
async def update_user(user_id: int, user_update: UserUpdate) -> str:
    """
    Updates an existing user's information. Only provided fields will be updated.
    
    Args:
        user_id: The unique identifier of the user to update
        user_update: Fields to update (all optional):
            - name: New first name
            - surname: New last name
            - email: New email (must be unique)
            - phone: New contact number
            - date_of_birth: New birth date
            - address: New address
            - gender: New gender
            - company: New employer
            - salary: New salary
            - credit_card: New payment info
            
    Returns:
        Confirmation message of successful update
        
    Note:
        Unchanged fields should be omitted from the request
    """
    return await user_client.update_user(user_id, user_update)

# ==================== MCP RESOURCES ====================

#TODO:
# Provides screenshot with Swagger endpoints of User Service. We need for the case to show you that MCP servers can
# provide some static resources.
# https://gofastmcp.com/servers/resources
# ---
# 1. Create async method `get_flow_diagram` that returns bytes and mark as `@mcp.resource` with:
#   - uri = "users-management://flow-diagram"
#   - mime_type="image/png"
# 2. You need to get `flow.png` picture from `mcp_server` folder and return it as bytes.
# 3. Don't forget to provide resource description

@mcp.resource(uri="users-management://flow-diagram", mime_type="image/png")
async def get_flow_diagram() -> bytes:
    """
    Provides a visual flow diagram showing the User Management Service API endpoints.
    This diagram illustrates all available REST endpoints and their relationships.
    
    Returns:
        PNG image bytes containing the swagger/API flow diagram
    """
    flow_path = Path(__file__).parent / "flow.png"
    return flow_path.read_bytes()


# ==================== MCP PROMPTS ====================

#TODO:
# Provides static prompts that can be used by Clients
# https://gofastmcp.com/servers/prompts
# ---
# Prompts are prepared, you need just properly return them and provide descriptions of them"

SEARCH_STRATEGY_PROMPT = """
You are helping users search through a dynamic user database. The database contains 
realistic synthetic user profiles with the following searchable fields:

## Available Search Parameters
- **name**: First name (partial matching, case-insensitive)
- **surname**: Last name (partial matching, case-insensitive)  
- **email**: Email address (partial matching, case-insensitive)
- **gender**: Exact match (male, female, other, prefer_not_to_say)

## Search Strategy Guidance

### For Name Searches
- Use partial names: "john" finds John, Johnny, Johnson, etc.
- Try common variations: "mike" vs "michael", "liz" vs "elizabeth"
- Consider cultural name variations

### For Email Searches  
- Search by domain: "gmail" for all Gmail users
- Search by name patterns: "john" for emails containing john
- Use company names to find business emails

### For Demographic Analysis
- Combine gender with other criteria for targeted searches
- Use broad searches first, then narrow down

### Effective Search Combinations
- Name + Gender: Find specific demographic segments
- Email domain + Surname: Find business contacts
- Partial names: Cast wider nets for common names

## Example Search Patterns
```
"Find all Johns" → name="john"
"Gmail users named Smith" → email="gmail" + surname="smith"  
"Female users with company emails" → gender="female" + email="company"
"Users with Johnson surname" → surname="johnson"
```

## Tips for Better Results
1. Start broad, then narrow down
2. Try variations of names (John vs Johnny)
3. Use partial matches creatively
4. Combine multiple criteria for precision
5. Remember searches are case-insensitive

When helping users search, suggest multiple search strategies and explain 
why certain approaches might be more effective for their goals.
"""

USER_PROFILE_CREATION_PROMPT = """
You are helping create realistic user profiles for the system. Follow these guidelines 
to ensure data consistency and realism.

## Required Fields
- **name**: 2-50 characters, letters only, culturally appropriate
- **surname**: 2-50 characters, letters only  
- **email**: Valid format, must be unique in system
- **about_me**: Rich, realistic biography (see guidelines below)

## Optional Fields Best Practices
- **phone**: Use E.164 format (+1234567890) when possible
- **date_of_birth**: YYYY-MM-DD format, realistic ages (18-80)
- **gender**: Use standard values (male, female, other, prefer_not_to_say)
- **company**: Real-sounding company names
- **salary**: $30,000-$200,000 range for employed individuals

## Address Guidelines
Provide complete, realistic addresses:
- **country**: Full country names
- **city**: Actual city names  
- **street**: Realistic street addresses
- **flat_house**: Apartment/unit format (Apt 123, Unit 5B, Suite 200)

## Credit Card Guidelines  
Generate realistic but non-functional card data:
- **num**: 16 digits formatted as XXXX-XXXX-XXXX-XXXX
- **cvv**: 3 digits (000-999)
- **exp_date**: MM/YYYY format, future dates only

## Biography Creation ("about_me")
Create engaging, realistic biographies that include:

### Personality Elements
- 1-3 personality traits (curious, adventurous, analytical, etc.)
- Authentic voice and writing style
- Cultural and demographic appropriateness

### Interests & Hobbies  
- 2-4 specific hobbies or activities
- 1-3 broader interests or passion areas
- 1-2 life goals or aspirations

### Biography Templates
Use varied narrative structures:
- "I'm a [trait] person who loves [hobbies]..."
- "When I'm not working, you can find me [activity]..."  
- "Life is all about balance for me. I enjoy [interests]..."
- "As someone who's [trait], I find great joy in [hobby]..."

## Data Validation Reminders
- Email uniqueness is enforced (check existing users)
- Phone numbers should follow consistent formatting
- Date formats must be exact (YYYY-MM-DD)
- Credit card expiration dates must be in the future
- Salary values should be realistic for the demographic

## Cultural Sensitivity
- Match names to appropriate cultural backgrounds
- Consider regional variations in address formats
- Use realistic company names for the user's location
- Ensure hobbies and interests are culturally appropriate

When creating profiles, aim for diversity in:
- Geographic representation
- Age distribution  
- Interest variety
- Socioeconomic backgrounds
- Cultural backgrounds
"""

@mcp.prompt()
async def search_strategy() -> str:
    """
    Provides comprehensive guidance on formulating effective user search queries.
    Includes search parameters, strategies, combinations, and tips for better results.
    Use this when you need help constructing optimal search queries.
    """
    return SEARCH_STRATEGY_PROMPT

@mcp.prompt()
async def user_profile_creation() -> str:
    """
    Detailed guidelines for creating realistic and diverse user profiles.
    Covers required fields, optional fields, data formats, validation rules,
    biography creation, and cultural sensitivity considerations.
    Use this before adding new users to ensure profile quality.
    """
    return USER_PROFILE_CREATION_PROMPT


if __name__ == "__main__":
    #TODO:
    # Run server with `transport="streamable-http"`
    mcp.run(transport="streamable-http")
