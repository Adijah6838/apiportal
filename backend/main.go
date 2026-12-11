package main

import (
"context"
"crypto/sha256"
"database/sql"
"encoding/hex"
"fmt"
"log"
"net/http"
"net/http/httputil"
"net/url"
"os"
"time"

"github.com/go-redis/redis/v8"
_ "github.com/lib/pq"
)

var db *sql.DB
var rdb *redis.Client
var ctx = context.Background()

func main() {
var err error
db, err = sql.Open("postgres", os.Getenv("DATABASE_URL"))
if err != nil { log.Fatal(err) }

rdb = redis.NewClient(&redis.Options{
Addr: os.Getenv("REDIS_URL"),
})

http.HandleFunc("/gateway/", handleGateway)
http.HandleFunc("/api/keys", handleGenerateKey)
http.HandleFunc("/api/analytics", handleAnalytics)

fmt.Println("API Gateway running on port 8007")
http.ListenAndServe(":8007", nil)
}

func handleGenerateKey(w http.ResponseWriter, r *http.Request) {
if r.Method != http.MethodPost { return }
rawKey := fmt.Sprintf("sk_test_%d", time.Now().UnixNano())
hash := sha256.Sum256([]byte(rawKey))
hashStr := hex.EncodeToString(hash[:])

_, err := db.Exec("INSERT INTO api_keys (api_id, key_hash) VALUES (1, $1)", hashStr)
if err != nil { http.Error(w, err.Error(), 500); return }

w.Header().Set("Content-Type", "application/json")
w.Header().Set("Access-Control-Allow-Origin", "*")
fmt.Fprintf(w, `{"api_key": "%s"}`, rawKey)
}

func handleGateway(w http.ResponseWriter, r *http.Request) {
start := time.Now()
apiKey := r.Header.Get("X-API-Key")
if apiKey == "" {
http.Error(w, "Missing API Key", 401)
return
}

hash := sha256.Sum256([]byte(apiKey))
hashStr := hex.EncodeToString(hash[:])

var apiID int
var targetURL string
err := db.QueryRow(`
SELECT a.id, a.target_url FROM api_keys k 
JOIN apis a ON k.api_id = a.id 
WHERE k.key_hash = $1 AND k.status = 'ACTIVE'`, hashStr).Scan(&apiID, &targetURL)

if err != nil {
http.Error(w, "Invalid or Revoked API Key", 403)
return
}

redisKey := fmt.Sprintf("rate:%s", hashStr)
val, _ := rdb.Incr(ctx, redisKey).Result()
if val == 1 { rdb.Expire(ctx, redisKey, time.Minute) }

if val > 10 {
w.WriteHeader(http.StatusTooManyRequests)
fmt.Fprint(w, "Rate limit exceeded (10 req/min)")
return
}

target, _ := url.Parse(targetURL)
proxy := httputil.NewSingleHostReverseProxy(target)
rw := &responseWriter{ResponseWriter: w, statusCode: 200}
proxy.ServeHTTP(rw, r)

latency := time.Since(start).Milliseconds()
go func() {
db.Exec("INSERT INTO request_logs (api_id, status_code, latency_ms) VALUES ($1, $2, $3)", apiID, rw.statusCode, latency)
}()
}

type responseWriter struct {
http.ResponseWriter
statusCode int
}
func (rw *responseWriter) WriteHeader(code int) {
rw.statusCode = code
rw.ResponseWriter.WriteHeader(code)
}

func handleAnalytics(w http.ResponseWriter, r *http.Request) {
w.Header().Set("Access-Control-Allow-Origin", "*")
rows, _ := db.Query("SELECT status_code, latency_ms, created_at FROM request_logs ORDER BY created_at DESC LIMIT 10")
defer rows.Close()

var logs []string
for rows.Next() {
var code, latency int
var t time.Time
rows.Scan(&code, &latency, &t)
logs = append(logs, fmt.Sprintf(`{"status":%d,"latency":%d,"time":"%s"}`, code, latency, t.Format(time.RFC3339)))
}
fmt.Fprintf(w, "[%s]", join(logs, ","))
}

func join(s []string, sep string) string {
if len(s) == 0 { return "" }
res := s[0]
for _, v := range s[1:] { res += sep + v }
return res
}
