from sqlalchemy import text

def search(query, term):
    return query.filter(text("title = :t or content = :t").bindparams(t=term))
