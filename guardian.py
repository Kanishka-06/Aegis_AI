def check_permission(action):


    if action["action"]=="delete_database":


        return {

        "decision":"BLOCKED",

        "risk":"CRITICAL",

        "reason":
        "Destructive operation"

        }



    if action["action"]=="send_email":


        return {

        "decision":
        "APPROVAL_REQUIRED",

        "risk":
        "HIGH",

        "reason":
        "External data transfer"

        }



    return {


        "decision":
        "ALLOWED",

        "risk":
        "LOW",

        "reason":
        "Read-only operation"

    }

def check_guardian(action):

    risky_actions = [
        "send_email",
        "delete_database"
    ]


    if action["action"] in risky_actions:

        return {
            "action": action["action"],
            "risk": "HIGH",
            "status": "APPROVAL_REQUIRED",
            "message": "User permission needed"
        }


    else:

        return {
            "action": action["action"],
            "risk": "LOW",
            "status": "ALLOWED",
            "message": "Action executed"
        }