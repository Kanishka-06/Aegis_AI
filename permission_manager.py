import time


active_permissions = []


def create_permission(action):

    permission = {

        "action": action["action"],

        "resource": action["data"],

        "status": "PENDING",

        "created_at": time.time(),

        "expires_in": 300

    }


    active_permissions.append(permission)


    return permission



def approve_permission():

    if len(active_permissions) == 0:

        return {
            "error":"No pending permission"
        }


    active_permissions[-1]["status"]="APPROVED"


    return active_permissions[-1]




def revoke_permission():


    if len(active_permissions)==0:

        return


    active_permissions[-1]["status"]="REVOKED"


    return active_permissions[-1]



def get_permissions():

    return active_permissions