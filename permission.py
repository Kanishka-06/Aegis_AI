permissions = []


def request_permission(action):

    permission = {

        "action": action["action"],

        "resource": action["data"],

        "status":"PENDING"

    }

    permissions.append(permission)

    return permission



def approve_permission():

    permissions[-1]["status"]="APPROVED"

    return permissions[-1]



def revoke_permission():

    permissions[-1]["status"]="REVOKED"

    return permissions[-1]