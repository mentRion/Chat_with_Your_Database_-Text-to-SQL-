TABLE_SCHEMAS = [
    {
        "table_name": "Customer",
        "description": """
        Table: Customer
        Purpose: Stores registered store customers, their geographic location, contact info, and assigned sales support representative.
        Columns:
        - CustomerId (INTEGER, PK): Unique customer identifier.
        - FirstName (TEXT): Customer's first name.
        - LastName (TEXT): Customer's last name.
        - Company (TEXT): Company name (nullable for individual buyers).
        - Address, City, State, Country, PostalCode (TEXT): Billing address fields (e.g., Country values like 'USA', 'Canada', 'Brazil', 'France', 'Germany').
        - Phone, Fax, Email (TEXT): Contact details.
        - SupportRepId (INTEGER, FK -> Employee.EmployeeId): Assigned sales support agent.
        """
    },
    {
        "table_name": "Employee",
        "description": """
        Table: Employee
        Purpose: Store staff, managers, and sales support agents with reporting hierarchy and hire dates.
        Columns:
        - EmployeeId (INTEGER, PK): Unique employee ID.
        - LastName, FirstName (TEXT): Employee name.
        - Title (TEXT): Job title (e.g., 'Sales Support Agent', 'General Manager', 'IT Manager').
        - ReportsTo (INTEGER, FK -> Employee.EmployeeId): Manager's EmployeeId.
        - BirthDate, HireDate (DATETIME): Employee birth and hire timestamps.
        - City, State, Country (TEXT): Office location.
        """
    },
    {
        "table_name": "Invoice",
        "description": """
        Table: Invoice
        Purpose: Customer purchase order headers with billing location, invoice timestamp, and total order amount in USD.
        Columns:
        - InvoiceId (INTEGER, PK): Unique invoice ID.
        - CustomerId (INTEGER, FK -> Customer.CustomerId): Purchasing customer.
        - InvoiceDate (DATETIME): Timestamp of purchase (YYYY-MM-DD HH:MM:SS).
        - BillingAddress, BillingCity, BillingState, BillingCountry, BillingPostalCode (TEXT): Billing location.
        - Total (NUMERIC): Total invoice revenue in USD.
        """
    },
    {
        "table_name": "InvoiceLine",
        "description": """
        Table: InvoiceLine
        Purpose: Individual purchased tracks on each invoice, including unit price and quantity.
        Columns:
        - InvoiceLineId (INTEGER, PK): Unique line item ID.
        - InvoiceId (INTEGER, FK -> Invoice.InvoiceId): Parent invoice ID.
        - TrackId (INTEGER, FK -> Track.TrackId): Purchased audio/video track.
        - UnitPrice (NUMERIC): Price per track at time of sale in USD.
        - Quantity (INTEGER): Number of units purchased.
        """
    },
    {
        "table_name": "Track",
        "description": """
        Table: Track
        Purpose: Catalog of purchasable songs and media files with duration, file size, composer, and pricing.
        Columns:
        - TrackId (INTEGER, PK): Unique track identifier.
        - Name (TEXT): Song or track title.
        - AlbumId (INTEGER, FK -> Album.AlbumId): Album containing this track.
        - MediaTypeId (INTEGER, FK -> MediaType.MediaTypeId): Format (e.g., MPEG audio, AAC).
        - GenreId (INTEGER, FK -> Genre.GenreId): Music genre (e.g., Rock, Jazz, Metal).
        - Composer (TEXT): Songwriter/composer name (nullable).
        - Milliseconds (INTEGER): Track length in milliseconds (divide by 60000.0 for minutes).
        - Bytes (INTEGER): File size in bytes.
        - UnitPrice (NUMERIC): Retail price in USD (typically 0.99 or 1.99).
        """
    },
    {
        "table_name": "Album",
        "description": """
        Table: Album
        Purpose: Music albums linked to recording artists.
        Columns:
        - AlbumId (INTEGER, PK): Unique album ID.
        - Title (TEXT): Album title.
        - ArtistId (INTEGER, FK -> Artist.ArtistId): Recording artist.
        """
    },
    {
        "table_name": "Artist",
        "description": """
        Table: Artist
        Purpose: Recording artists and bands in the catalog.
        Columns:
        - ArtistId (INTEGER, PK): Unique artist ID.
        - Name (TEXT): Artist or band name.
        """
    },
    {
        "table_name": "Genre",
        "description": """
        Table: Genre
        Purpose: Music and media genres (e.g., 'Rock', 'Jazz', 'Metal', 'Latin', 'Classical').
        Columns:
        - GenreId (INTEGER, PK): Unique genre ID.
        - Name (TEXT): Genre name.
        """
    }
]

FEW_SHOT_EXAMPLES = [
    {
        "question": "Which top 5 countries generated the highest total invoice revenue?",
        "sql": """
        SELECT BillingCountry, ROUND(SUM(Total), 2) AS total_revenue
        FROM Invoice
        GROUP BY BillingCountry
        ORDER BY total_revenue DESC
        LIMIT 5;
        """
    },
    {
        "question": "Who are the top 5 best-selling artists by total revenue?",
        "sql": """
        SELECT ar.Name AS artist_name, ROUND(SUM(il.UnitPrice * il.Quantity), 2) AS revenue
        FROM InvoiceLine il
        JOIN Track t ON il.TrackId = t.TrackId
        JOIN Album al ON t.AlbumId = al.AlbumId
        JOIN Artist ar ON al.ArtistId = ar.ArtistId
        GROUP BY ar.ArtistId, ar.Name
        ORDER BY revenue DESC
        LIMIT 5;
        """
    },
    {
        "question": "How much total sales revenue did each Sales Support Agent generate?",
        "sql": """
        SELECT e.FirstName || ' ' || e.LastName AS agent_name, ROUND(SUM(i.Total), 2) AS total_sales
        FROM Employee e
        JOIN Customer c ON e.EmployeeId = c.SupportRepId
        JOIN Invoice i ON c.CustomerId = i.CustomerId
        GROUP BY e.EmployeeId
        ORDER BY total_sales DESC;
        """
    },
    {
        "question": "Which music genres have the most tracks in the catalog?",
        "sql": """
        SELECT g.Name AS genre, COUNT(t.TrackId) AS track_count
        FROM Genre g
        JOIN Track t ON g.GenreId = t.GenreId
        GROUP BY g.GenreId, g.Name
        ORDER BY track_count DESC;
        """
    }
]