from sqlalchemy import text

def search(query, term):
    # expect: py.sqlalchemy.text-formatted
    return query.filter(text("title = '%s' or content = '%s'" % (term, term)))
