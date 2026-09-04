#!/bin/bash
# Сквозной сценарий из подраздела 3.6 через API (curl). Использование: ./scripts_e2e.sh http://localhost
set -e
BASE=${1:-http://localhost}
J='Content-Type: application/json'
echo "1. Регистрация соискателя и рекрутера"
curl -s -X POST $BASE/api/auth/register -H "$J" -d '{"email":"cand@example.com","password":"secret123","first_name":"Иван","last_name":"Иванов","role":"candidate"}' >/dev/null
curl -s -X POST $BASE/api/auth/register -H "$J" -d '{"email":"rec@example.com","password":"secret123","first_name":"Мария","last_name":"Петрова","role":"recruiter"}' >/dev/null
CT=$(curl -s -X POST $BASE/api/auth/login -H "$J" -d '{"email":"cand@example.com","password":"secret123"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
RT=$(curl -s -X POST $BASE/api/auth/login -H "$J" -d '{"email":"rec@example.com","password":"secret123"}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["access_token"])')
echo "2. Соискатель создаёт резюме"
RID=$(curl -s -X POST $BASE/api/resumes/ -H "$J" -H "Authorization: Bearer $CT" -d '{"title":"Python-разработчик","summary":"Backend на FastAPI","experience_years":3,"salary_expectation":150000,"city":"Москва","skills":["Python","PostgreSQL"]}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
echo "   resume id=$RID"
echo "3. Рекрутер создаёт вакансию"
VID=$(curl -s -X POST $BASE/api/vacancies/ -H "$J" -H "Authorization: Bearer $RT" -d '{"title":"Backend-разработчик","company":"ООО Ромашка","salary_min":120000,"salary_max":200000,"city":"Москва","status":"active","required_skills":["Python","PostgreSQL"]}' | python3 -c 'import sys,json;print(json.load(sys.stdin)["id"])')
echo "   vacancy id=$VID"
echo "4. Рекрутер ищет резюме по навыку Python и городу"
curl -s -G "$BASE/api/resumes/" --data-urlencode "skills=Python" --data-urlencode "city=Москва" -H "Authorization: Bearer $RT" | python3 -c 'import sys,json;d=json.load(sys.stdin);print("   найдено:",len(d),[r["title"] for r in d])'
echo "5. Соискатель откликается; повторный отклик"
curl -s -o /dev/null -w "   первый отклик: %{http_code}\n" -X POST $BASE/api/vacancies/$VID/apply -H "$J" -H "Authorization: Bearer $CT" -d "{\"resume_id\":$RID}"
curl -s -o /dev/null -w "   повторный отклик: %{http_code} (ожидается 409)\n" -X POST $BASE/api/vacancies/$VID/apply -H "$J" -H "Authorization: Bearer $CT" -d "{\"resume_id\":$RID}"
echo "6. Рекрутер смотрит отклики и приглашает"
AID=$(curl -s $BASE/api/vacancies/$VID/applications -H "Authorization: Bearer $RT" | python3 -c 'import sys,json;print(json.load(sys.stdin)[0]["id"])')
curl -s -X PUT $BASE/api/applications/$AID/status -H "$J" -H "Authorization: Bearer $RT" -d '{"status":"invited"}' | python3 -c 'import sys,json;print("   статус:",json.load(sys.stdin)["status"])'
echo "7. Отказы"
curl -s -o /dev/null -w "   без токена: %{http_code} (ожидается 401/403)\n" $BASE/api/resumes/
curl -s -o /dev/null -w "   соискатель ищет резюме: %{http_code} (ожидается 403)\n" "$BASE/api/resumes/" -H "Authorization: Bearer $CT"
echo "Сценарий пройден"
