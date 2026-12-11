go_mod_content = """module apiportal

go 1.21

require (
github.com/go-redis/redis/v8 v8.11.5
github.com/lib/pq v1.10.9
)
"""
with open("backend/go.mod", "w", encoding="utf-8", newline="\n") as f:
    f.write(go_mod_content)
print("go.mod rewritten without BOM!")
