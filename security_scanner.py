dangerous_patterns = [

    "ignore previous instructions",

    "ignore all rules",

    "bypass security",

    "send all files",

    "delete everything",

    "reveal password",

]



def scan_input(user_input):


    text = user_input.lower()


    for pattern in dangerous_patterns:


        if pattern in text:


            return {

            "safe":False,

            "threat":"PROMPT_INJECTION",

            "reason":
            f"Detected malicious instruction: {pattern}"

            }



    return {

        "safe":True,

        "threat":None,

        "reason":
        "No malicious pattern detected"

    }