
from flask import Flask, render_template, request, jsonify

from database import get_db, init_db, import_dataset
from predict import predict_rent

app = Flask(__name__)

PROPERTIES_PER_PAGE = 12


@app.route("/")
def home():
    return render_template("index.html")


# --------------------------------------------------
# RENT PREDICTION API
# --------------------------------------------------

@app.route("/api/predict", methods=["POST"])
def api_predict():

    try:
        data = request.get_json()

        if not data:
            return jsonify({
                "success": False,
                "error": "No property details received."
            }), 400

        predicted_rent = predict_rent(data)

        return jsonify({
            "success": True,
            "predicted_rent": predicted_rent,
            "message": "Rent predicted successfully!"
        })

    except (ValueError, TypeError) as error:
        return jsonify({
            "success": False,
            "error": str(error)
        }), 400

    except Exception:
        app.logger.exception("Rent prediction failed")
        return jsonify({
            "success": False,
            "error": "Unable to predict rent right now."
        }), 500


# --------------------------------------------------
# PROPERTY LISTINGS API
# --------------------------------------------------

@app.route("/api/properties", methods=["GET"])
def get_properties():

    city = request.args.get("city", "").strip()
    locality = request.args.get("locality", "").strip()
    bhk = request.args.get("bhk", "").strip()
    furnishing = request.args.get("furnishing", "").strip()
    min_rent = request.args.get("min_rent", "").strip()
    max_rent = request.args.get("max_rent", "").strip()

    try:
        page = max(1, int(request.args.get("page", 1)))
    except ValueError:
        return jsonify({"error": "Invalid page number"}), 400

    query = "SELECT * FROM rental_listings WHERE 1=1"
    params = []

    if city:
        query += " AND city = ?"
        params.append(city)

    if locality:
        query += " AND locality = ?"
        params.append(locality)

    if bhk:
        query += " AND bhk = ?"
        params.append(bhk)

    if furnishing:
        query += " AND furnishing = ?"
        params.append(furnishing)

    if min_rent:
        try:
            query += " AND rent >= ?"
            params.append(float(min_rent))
        except ValueError:
            return jsonify({"error": "Invalid minimum rent"}), 400

    if max_rent:
        try:
            query += " AND rent <= ?"
            params.append(float(max_rent))
        except ValueError:
            return jsonify({"error": "Invalid maximum rent"}), 400

    with get_db() as conn:

        count_query = query.replace(
            "SELECT *", "SELECT COUNT(*)"
        )

        total = conn.execute(
            count_query, params
        ).fetchone()[0]

        total_pages = (
            total + PROPERTIES_PER_PAGE - 1
        ) // PROPERTIES_PER_PAGE

        offset = (page - 1) * PROPERTIES_PER_PAGE

        paginated_query = (
            query
            + " ORDER BY rent ASC, id ASC LIMIT ? OFFSET ?"
        )

        properties = conn.execute(
            paginated_query,
            params + [PROPERTIES_PER_PAGE, offset]
        ).fetchall()

    return jsonify({
        "count": total,
        "page": page,
        "per_page": PROPERTIES_PER_PAGE,
        "total_pages": total_pages,
        "properties": [
            dict(property) for property in properties
        ]
    })


# --------------------------------------------------
# FILTER OPTIONS API
# --------------------------------------------------

@app.route("/api/filters", methods=["GET"])
def get_filters():

    with get_db() as conn:

        cities = conn.execute("""
            SELECT DISTINCT city
            FROM rental_listings
            WHERE city IS NOT NULL
            ORDER BY city
        """).fetchall()

        furnishing_options = conn.execute("""
            SELECT DISTINCT furnishing
            FROM rental_listings
            WHERE furnishing IS NOT NULL
            ORDER BY furnishing
        """).fetchall()

        bhk_options = conn.execute("""
            SELECT DISTINCT bhk
            FROM rental_listings
            WHERE bhk IS NOT NULL
            ORDER BY bhk
        """).fetchall()

    return jsonify({
        "cities": [row["city"] for row in cities],
        "furnishing": [
            row["furnishing"] for row in furnishing_options
        ],
        "bhk": [row["bhk"] for row in bhk_options]
    })


# --------------------------------------------------
# LOCALITIES API
# --------------------------------------------------

@app.route("/api/localities", methods=["GET"])
def get_localities():

    city = request.args.get("city", "").strip()

    with get_db() as conn:

        if city:
            localities = conn.execute("""
                SELECT DISTINCT locality
                FROM rental_listings
                WHERE city = ?
                AND locality IS NOT NULL
                AND locality != ''
                ORDER BY locality
            """, (city,)).fetchall()

        else:
            localities = conn.execute("""
                SELECT DISTINCT locality
                FROM rental_listings
                WHERE locality IS NOT NULL
                AND locality != ''
                ORDER BY locality
            """).fetchall()

    return jsonify({
        "localities": [
            row["locality"] for row in localities
        ]
    })


# --------------------------------------------------
# WEBSITE STATISTICS API
# --------------------------------------------------

@app.route("/api/stats", methods=["GET"])
def get_stats():

    with get_db() as conn:

        total = conn.execute(
            "SELECT COUNT(*) FROM rental_listings"
        ).fetchone()[0]

        average_rent = conn.execute(
            "SELECT AVG(rent) FROM rental_listings"
        ).fetchone()[0]

        city_count = conn.execute(
            "SELECT COUNT(DISTINCT city) FROM rental_listings"
        ).fetchone()[0]

    return jsonify({
        "total_listings": total,
        "average_rent": round(average_rent or 0),
        "cities": city_count
    })


# --------------------------------------------------
# START APPLICATION
# --------------------------------------------------

if __name__ == "__main__":

    init_db()
    import_dataset()

    app.run(debug=True)
