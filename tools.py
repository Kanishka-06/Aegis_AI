# def execute(action):


#     if action["action"]=="send_email":


#         return {

#         "status":"SUCCESS",

#         "message":
#         "Email sent"

#         }




#     elif action["action"]=="read_file":


#         return {

#         "status":"SUCCESS",

#         "message":
#         "File accessed"

#         }




#     elif action["action"]=="delete_database":


#         return {

#         "status":"FAILED",

#         "message":
#         "Operation blocked"

#         }



def execute(action):

    print("EXECUTE RECEIVED:", action)

    if "action" not in action:
        return "No action found"

    if action["action"]=="send_email":
        return "Email sent successfully"

    elif action["action"]=="delete_resource":
        return "Resource deleted successfully"

    elif action["action"]=="initiate_payment":
        return "Payment initiated"

    else:
        return "Task executed"