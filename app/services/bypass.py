from ..interfaces.interface import BypassEmail,BypassConfig
from typing import Dict, List, Optional
import os
import yaml
def get_ticket_bypass_dict() -> Dict[str, int]:
    """
    Reads the YAML file and converts it into a quick-lookup dictionary:
    {"email@example.com": 2}
    """
    if not os.path.exists("bypass.yaml"):
        return {}

    with open("bypass.yaml", "r") as file:
        try:
            data = yaml.safe_load(file)
            # Validate data structure using Pydantic
            config = BypassConfig(**data)
            
            # Convert to a flat dict for O(1) fast lookup: {email: count}
            return {entry.email: entry.number_ticket for entry in config.ticket_bypasses}
        except Exception as e:
            print(f"Error loading bypass YAML: {e}")
            return {}


def update_bypass_yaml(email,number_ticket_bought):
    
    if not os.path.exists("bypass.yaml"):
        return {}
    with open("bypass.yaml", "r") as file:
        data = yaml.safe_load(file)
    config = BypassConfig(**data)

    for entry in data["ticket_bypasses"]:
            if email==entry["email"]:
                entry["number_ticket"]=entry["number_ticket"]-number_ticket_bought
    with open("bypass.yaml","w") as newfile:
        yaml.dump(data,newfile)

#if __name__=="__main__":
   # update_bypass_yaml("cheikhsidibe13@gmail.com",2)