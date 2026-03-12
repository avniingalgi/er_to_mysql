def _sql_ident(name):
    return "`" + name.replace("`", "") + "`"

def _guess_type(attr):
    al = attr.lower()
    if al.endswith("id"):
        return "INT"
    return "VARCHAR(255)"

def json_to_mysql(data):
    entities = data.get("entities", [])
    relationships = data.get("relationships", [])

    out = []

    # Create normal tables
    for e in entities:
        cols = []
        for a in e["attributes"]:
            coltype = _guess_type(a)
            line = f"  {_sql_ident(a)} {coltype}"
            if a == e.get("primary_key"):
                line += " PRIMARY KEY"
            cols.append(line)
        out.append(f"CREATE TABLE {_sql_ident(e['name'])} (\n" + ",\n".join(cols) + "\n);")

    # Create junction tables from diamonds
    for r in relationships:
        rname = r["name"]
        # Get all entity PK fields to include
        fk_fields = []
        for e in entities:
            if e.get("primary_key"):
                fk_fields.append((e["name"], e["primary_key"]))

        cols = ["  EnrollmentID INT PRIMARY KEY AUTO_INCREMENT"]
        for t, k in fk_fields:
            cols.append(f"  {_sql_ident(k)} INT,\n  FOREIGN KEY ({_sql_ident(k)}) REFERENCES {_sql_ident(t)}({_sql_ident(k)})")

        # Format final
        cols = ",\n".join(cols)
        out.append(f"CREATE TABLE {_sql_ident(rname)} (\n{cols}\n);")

    return "\n\n".join(out) + "\n"
