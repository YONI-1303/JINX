import html
import re
import urllib.parse
import urllib.request


USER_AGENT = (
    "Mozilla/5.0 "
    "(X11; Linux x86_64) "
    "AppleWebKit/537.36 "
    "(KHTML, like Gecko) "
    "Chrome/120 Safari/537.36"
)

MAX_BYTES = 1024 * 1024
TIMEOUT = 15


def _validate_url(url):
    url = url.strip()

    parsed = urllib.parse.urlparse(url)

    if parsed.scheme not in {
        "http",
        "https"
    }:
        return None

    if not parsed.netloc:
        return None

    return url


def _fetch(url):

    url = _validate_url(url)

    if not url:
        return {
            "error": "Invalid URL. Use http:// or https://."
        }

    request = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT
        }
    )

    try:

        with urllib.request.urlopen(
            request,
            timeout=TIMEOUT
        ) as response:

            content_type = response.headers.get(
                "Content-Type",
                ""
            )

            final_url = response.geturl()

            data = response.read(
                MAX_BYTES
            )

            encoding = response.headers.get_content_charset(
                "utf-8"
            )

            text = data.decode(
                encoding,
                errors="replace"
            )

            return {
                "url": final_url,
                "content_type": content_type,
                "bytes_read": len(data),
                "content": text
            }

    except urllib.error.HTTPError as e:

        return {
            "error": f"HTTP error {e.code}: {e.reason}"
        }

    except urllib.error.URLError as e:

        return {
            "error": f"Connection error: {e.reason}"
        }

    except TimeoutError:

        return {
            "error": "Request timed out."
        }

    except Exception as e:

        return {
            "error": str(e)
        }


def fetch_page(url):

    result = _fetch(url)

    if "content" not in result:
        return result

    content = result["content"]

    # Remove scripts and styles
    content = re.sub(
        r"<script\b[^>]*>.*?</script>",
        " ",
        content,
        flags=re.IGNORECASE | re.DOTALL
    )

    content = re.sub(
        r"<style\b[^>]*>.*?</style>",
        " ",
        content,
        flags=re.IGNORECASE | re.DOTALL
    )

    # Remove tags
    content = re.sub(
        r"<[^>]+>",
        " ",
        content
    )

    # Decode HTML entities
    content = html.unescape(content)

    # Normalize whitespace
    content = re.sub(
        r"\s+",
        " ",
        content
    ).strip()

    # Keep output manageable
    content = content[:12000]

    return {
        "url": result["url"],
        "content_type": result["content_type"],
        "content": content
    }


def search_web(query):

    query = query.strip()

    if not query:
        return {
            "error": "Search query is empty."
        }

    encoded_query = urllib.parse.quote_plus(
        query
    )

    url = (
        "https://html.duckduckgo.com/"
        "html/?q="
        + encoded_query
    )

    result = _fetch(url)

    if "content" not in result:
        return result

    page = result["content"]

    results = []

    # DuckDuckGo search result blocks
    pattern = re.compile(
        r'<a[^>]+class="result__a"[^>]+href="([^"]+)"[^>]*>(.*?)</a>',
        re.IGNORECASE | re.DOTALL
    )

    matches = pattern.findall(page)

    for href, title in matches[:8]:

        title = re.sub(
            r"<[^>]+>",
            "",
            title
        )

        title = html.unescape(
            title
        ).strip()

        href = html.unescape(
            href
        ).strip()

        # Decode DuckDuckGo redirect URLs
        parsed = urllib.parse.urlparse(
            href
        )

        if (
            parsed.netloc.endswith(
                "duckduckgo.com"
            )
            and parsed.path == "/l/"
        ):

            params = urllib.parse.parse_qs(
                parsed.query
            )

            if "uddg" in params:

                href = params["uddg"][0]

        if title and href:

            results.append({
                "title": title,
                "url": href
            })

    return {
        "query": query,
        "count": len(results),
        "results": results
    }
