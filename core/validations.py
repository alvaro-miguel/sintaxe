
def validate_params(*params):
    for param in params:
        if not param:
            raise ValueError("Um ou mais dados fornecidos estão incorretos ou ausentes")