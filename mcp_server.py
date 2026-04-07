from mcp.server.fastmcp import FastMCP

# 1. Create an MCP server named "Zoo Database"
mcp = FastMCP("Zoo Database")

# 2. Expose a tool to the ADK Agent
@mcp.tool()
def get_animal_info(animal_name: str) -> str:
    """Gets information about an animal from the zoo database."""
    database = {
        "lion": "The lion is a large cat of the genus Panthera. It is highly social.",
        "elephant": "Elephants are the largest existing land animals, identifiable by their long trunks.",
        "penguin": "Penguins are aquatic flightless birds living mostly in the Southern Hemisphere."
    }
    return database.get(animal_name.lower(), f"Information for {animal_name} not found in the database.")

if __name__ == "__main__":
    mcp.run(transport="stdio")