from connection.RabbitMQ import RabbitMQConnector
from datetime import datetime, UTC, timedelta
import logging
import random
import uuid

logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
logger = logging.getLogger(__name__)


def random_date(start, end):
    """Gera uma data aleatória entre start e end"""
    delta = end - start
    random_seconds = random.randrange(int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


def generate_message():
    passes = ["ATA", "XPTI", "FSC"]
    farms = ["Farm ABC", "Farm XPTO", "Farm Delta", "Farm Omega"]
    slaughterhouses = [
        "Slaughterhouse XYZ",
        "Slaughterhouse Beta",
        "Slaughterhouse Prime",
    ]

    # datas entre 2020 e 2025
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2025, 12, 31)

    created_at = random_date(start_date, end_date).isoformat() + "Z"
    content_date = random_date(start_date, end_date).strftime("%Y-%m-%dT%H:%M:%SZ")

    message = {
        "version": "2.0",
        "type": "document",
        "status": "active",
        "validity": "invalid",
        "content": [random.choice(farms), random.choice(slaughterhouses), content_date],
        "signature": "QmFzZTY0U2lnbmF0dXJl",
        "created_at": created_at,
        "hash": str(uuid.uuid4()),
        "url_validation": f"https://validation.micro.org/doc/{uuid.uuid4()}",
        "pass_key": random.choice(passes),
    }

    # alterna preenchimento de modified_at e modified_by
    if random.choice([True, False]):
        message["modified_at"] = datetime.now(UTC).isoformat().replace("+00:00", "Z")
        message["modified_by"] = f"Inspector-{random.randint(1000, 9999)}"
    else:
        message["modified_at"] = None
        message["modified_by"] = None

    return message


def main():
    total_messages = 100_000_0
    queue_name = "document_queue"

    with RabbitMQConnector() as rmq:
        rmq.declare_queue(queue_name, durable=True)

        for i in range(total_messages):
            msg = generate_message()
            rmq.publish_message("", queue_name, msg)

            if i % 10000 == 0:
                print(f"{i} mensagens enviadas...")

if __name__ == "__main__":
    main()
