STATUS_CHOICE = {
    -1: 'Cancel',
    0: 'Pending Pay',
    1: 'Processing',
    2: 'Shipped',
    3: 'Delivered',
}


def get_tuple_status():
    return [(k, v) for k, v in STATUS_CHOICE.items()]


def display_status(status):
    return STATUS_CHOICE.get(int(status), 'Unknown Status')

def get_user_or_session(request):
    if request.user.is_authenticated:
        user = request.user
        session_key = None
    else:
        user = None
        session_key = request.session.session_key
        if session_key is None:
            request.session.create()
            session_key = request.session.session_key

    return user, session_key