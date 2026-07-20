import os
import json
import zipfile
from datetime import datetime, timedelta

import data
from config import Config


def archive_old_items(app):
    with app.app_context():
        cutoff_date = datetime.utcnow() - timedelta(days=app.config["DATA_RETENTION_DAYS"])
        cutoff_str = cutoff_date.isoformat()

        old_items = data.get_items_older_than(cutoff_str)

        if not old_items:
            app.logger.info("[archive] nothing old enough to archive")
            return None

        os.makedirs(Config.ARCHIVE_DIR, exist_ok=True)
        stamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        zip_path = os.path.join(Config.ARCHIVE_DIR, f"items_archive_{stamp}.zip")

        with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zip_file:
            zip_file.writestr("items.json", json.dumps(old_items, indent=2))

        deleted_count = data.delete_items_older_than(cutoff_str)

        app.logger.info(f"[archive] archived {deleted_count} item(s) -> {zip_path}")
        return zip_path