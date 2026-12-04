# race-service

The race service let you administrate the main domain objects race and race plan, startlist and results.

Based on the type of event (competition-format), list of race classes and a list of contestants, this service will support:

- generating a race plan, and
- generating races pr race classes with contestants and start times for each individual race,
- generating startlist,
- record individual result (time-events) on multiple timing points,
- create race results, and
- generate result lists pr ageclass.

The race service will support the following competition-formats:

- Interval Start competition,
- Mass start competition,
- Skiathlon competition,
- Pursuit,
- Individual sprint competition,
- Team sprint competition, and
- Relay competitions.

cf <https://assets.fis-ski.com/image/upload/v1624284540/fis-prod/assets/ICR_CrossCountry_2022_clean.pdf>

## Example of usage

Docs available at http://localhost:8080/docs when running the API with docker compose (http://localhost:8000/docs when running it locally).

### Scenario: generate raceplan and startlist for an event

```shell
% # Login to get a token:
% curl -H "Content-Type: application/json" \
  -X POST \
  --data '{"username":"admin","password":"passw123"}' \
  http://localhost:8083/login
% export ACCESS="" #token from response
% # Create the event:
% curl -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS" \
  -X POST \
  --data @tests/files/event_individual_sprint.json \
  http://localhost:8081/events
% # Find the id of the event:
% curl http://localhost:8081/events
% # Give the event its own copy of a competition format (race-service reads only this):
% jq --arg id "$(uuidgen)" '. + {id: $id}' tests/files/competition_format_individual_sprint.json | \
  curl -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS" \
  -X PUT \
  --data @- \
  http://localhost:8081/events/1234/format # use the id from the event in previous step
% # Add contestants to the event
% curl -H "Content-Type: multipart/form-data" \
  -H "Authorization: Bearer $ACCESS" \
  -X POST \
  -F "file=@tests/files/contestants_all.csv; type=text/csv" \
  http://localhost:8081/events/1234/contestants/file # use the id from the event in previous step
% # Generate raceclasses based on contestants
% curl -H "Authorization: Bearer $ACCESS" \
  -X POST \
  http://localhost:8081/events/1234/generate-raceclasses
% # Generate raceplan:
% curl -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS" \
  -X POST \
  --data '{"event_id": "1234"}' \
  http://localhost:8080/raceplans/generate-raceplan-for-event
% curl -H "Authorization: Bearer $ACCESS"  http://localhost:8080/raceplans?eventId=1234
% curl -H "Authorization: Bearer $ACCESS"  http://localhost:8080/races?eventId=1234
% # Assign bibs to contestants:
% curl -H "Authorization: Bearer $ACCESS" \
  -X POST \
  http://localhost:8081/events/1234/contestants/assign-bibs
% # Finally, generate the startlist:
% curl -H "Content-Type: application/json" \
  -H "Authorization: Bearer $ACCESS" \
  -X POST \
  --data '{"event_id": "1234"}' \
  http://localhost:8080/startlists/generate-startlist-for-event
% # Inspect the startlist:
% curl http://localhost:8080/startlists?eventId=1234
```

## Develop and run locally

### Requirements

- [uv](https://docs.astral.sh/uv/)

```shell
% curl -LsSf https://astral.sh/uv/install.sh | sh
```

### Install software

```shell
% git clone https://github.com/langrenn-sprint/race-service.git
% cd race-service
% uv sync
```

### Environment variables

To run the service locally, you need to supply a set of environment variables. A simple way to solve this is to supply a .env file in the root directory.

A minimal .env:

```shell
JWT_SECRET=test_jwt_secret_key_for_development_do_not_use_in_production_12345
JWT_EXP_DELTA_SECONDS=3600
ADMIN_USERNAME=admin
ADMIN_PASSWORD=passw123
DB_USER=admin
DB_PASSWORD=admin
LOGGING_LEVEL=DEBUG
```

### Running the API locally

Start the server locally:

```shell
% uv run --env-file .env fastapi dev
```

### Running the API in a asgi-server (uvicorn)

```shell
% uv run --env-file .env uvicorn app:api --host 0.0.0.0 --port 8000 --workers 1 --log-config=logging.yaml
```

### Running the asgi-server in Docker

To build and run the api in a Docker container:

```shell
% docker build -t ghcr.io/langrenn-sprint/race-service:latest .
% docker run --env-file .env -p 8080:8000 -d ghcr.io/langrenn-sprint/race-service:latest
```

The easier way would be with docker-compose:

```shell
docker-compose up --build
```

### Running tests

We use [pytest](https://docs.pytest.org/en/latest/) for contract testing.

To run linters, checkers and tests:

```shell
% uv run poe release
```

To run specific test:

```shell
% uv run poe integration-test --no-cov -- test_create_race_adapter_fails
```

To run tests with logging, do:

```shell
% uv run poe integration-test --log-cli-level=DEBUG
```
