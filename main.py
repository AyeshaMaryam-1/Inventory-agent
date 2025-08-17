import os
from agents import Agent, RunConfig, OpenAIChatCompletionsModel, Runner, AsyncOpenAI, function_tool
from dotenv import load_dotenv

load_dotenv()
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
BASE_URL = os.getenv("BASE_URL")
MODEL = os.getenv("MODEL")

external_client = AsyncOpenAI(api_key=GEMINI_API_KEY, base_url=BASE_URL)
model = OpenAIChatCompletionsModel(model=MODEL, openai_client=external_client)
config = RunConfig(model=model, model_provider=external_client)

inventory = []

@function_tool
def warehouse_inventory(action: str, item: str = None, quantity: int = None, new_quantity: int = None) -> str:
    """
    Manage warehouse inventory with quantity.
    action = add, delete, update
    """
    global inventory

    if action == "add":
        if item and quantity:
            for entry in inventory:
                if entry["item"] == item:
                    entry["quantity"] += quantity
                    return f"Added {quantity} more {item}. Current stock: {entry['quantity']}"
            inventory.append({"item": item, "quantity": quantity})
            return f"Added new item {item} with quantity {quantity}. Current inventory: {inventory}"
        return "Please provide item and quantity to add."

    elif action == "delete":
        if item and quantity:
            for entry in inventory:
                if entry["item"] == item:
                    if entry["quantity"] <= quantity:
                        inventory.remove(entry)
                        return f"Deleted all of {item}. Current inventory: {inventory}"
                    else:
                        entry["quantity"] -= quantity
                        return f"Deleted {quantity} of {item}. Remaining stock: {entry['quantity']}"
            return f"Item '{item}' not found."
        return "Please provide item and quantity to delete."

    elif action == "update":
        if item and new_quantity is not None:
            for entry in inventory:
                if entry["item"] == item:
                    entry["quantity"] = new_quantity
                    return f"Updated {item} to {new_quantity}. Current inventory: {inventory}"
            return f"Item '{item}' not found."
        return "Please provide item and new_quantity to update."

    return "Invalid action. Use add, delete, or update."


agent = Agent(
    name="Warehouse Inventory Agent",
    tools=[warehouse_inventory],
    instructions="You manage warehouse inventory using one tool: warehouse_inventory. You can add, delete, or update items with quantities."
)

if __name__ == "__main__":
    while True:
        action = input("\nEnter action (add/delete/update/exit): ").strip().lower()
        if action == "exit":
            print("Exiting.")
            break

        item, quantity, new_quantity = None, None, None
        if action == "add":
            item = input("Enter item name: ").strip()
            quantity = int(input("Enter quantity: ").strip())
        elif action == "delete":
            item = input("Enter item name: ").strip()
            quantity = int(input("Enter quantity to delete: ").strip())
        elif action == "update":
            item = input("Enter item name: ").strip()
            new_quantity = int(input("Enter new quantity: ").strip())

        result = Runner.run_sync(
            agent,
            f"Action: {action}, Item: {item}, Quantity: {quantity}, New Quantity: {new_quantity}",
            run_config=config,
        )
        print("Agent:", result.final_output)
