"""Redis cache-aside helpers for the leads list (Day 12, Step 5).

Fail-open by design: if REDIS_URL is unset or Redis is unreachable,
every helper quietly does nothing and the API serves from PostgreSQL.
A cache must never take the API down.
"""

import json
import os

import redis

LEADS_TTL_SECONDS = 60

_client = None


def _get_client():
    global _client
    if _client is None:
        url = os.environ.get("REDIS_URL")
        if not url:
            return None
        # Azure Managed Redis runs OSS cluster mode. Through the
        # private endpoint the cluster announces its real topology
        # and answers a plain client with MOVED redirects it cannot
        # follow (Day 13 addendum, issues log #14), so the client
        # must be the cluster client, which follows the topology.
        _client = redis.cluster.RedisCluster.from_url(
            url, socket_connect_timeout=2, socket_timeout=2
        )
    return _client

def _leads_key(limit, offset):
    # Day 14: one cache key per page. Without the page in the key,
    # a request for page 2 would be served page 1's data.
    return f"leads:limit={limit}:offset={offset}"


def get_cached_leads(limit, offset):
    client = _get_client()
    if client is None:
        return None
    try:
        raw = client.get(_leads_key(limit, offset))
    except redis.RedisError:
        return None
    return json.loads(raw) if raw else None


def set_cached_leads(leads, limit, offset):
    client = _get_client()
    if client is None:
        return
    try:
        client.setex(_leads_key(limit, offset), LEADS_TTL_SECONDS, json.dumps(leads))
    except redis.RedisError:
        pass

def invalidate_leads_cache():
    client = _get_client()
    if client is None:
        return
    try:
        # A write can change any page, so every page key goes.
        # scan_iter walks the keys a batch at a time instead of
        # blocking the server the way KEYS would.
        for key in client.scan_iter(match="leads:*"):
            client.delete(key)
    except redis.RedisError:
        pass
