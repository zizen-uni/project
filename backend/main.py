import os
from contextlib import closing
from flask import Flask, request, jsonify
import psycopg2
from psycopg2.extras import RealDictCursor

app = Flask(__name__)


# PostgreSQL 연결
def get_connection():
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "127.0.0.1"),
        port=5432,
        database="boarddb",
        user="boarduser",
        password=os.environ["DB_PASSWORD"]
    )


# SQL 실행 함수
def execute(sql, params=(), many=False):
    with closing(get_connection()) as conn:
        with conn:
            with conn.cursor(cursor_factory=RealDictCursor) as cur:
                cur.execute(sql, params)
                if many:
                    return cur.fetchall()
                return cur.fetchone()


# 게시글 목록 조회
@app.route('/api/posts', methods=['GET'])
def get_posts():
    posts = execute(
        "SELECT * FROM posts ORDER BY id DESC",
        many=True
    )
    return jsonify(posts)


# 게시글 작성
@app.route('/api/posts', methods=['POST'])
def create_post():
    data = request.get_json()
    post = execute(
        "INSERT INTO posts (title, content) VALUES (%s, %s) RETURNING *",
        (data['title'], data['content'])
    )
    return jsonify(post), 201


# 게시글 수정
@app.route('/api/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    data = request.get_json()
    post = execute(
        "UPDATE posts SET title=%s, content=%s WHERE id=%s RETURNING *",
        (data['title'], data['content'], post_id)
    )
    if post is None:
        return jsonify({"message": "게시글 없음"}), 404

    return jsonify(post)


# 게시글 삭제
@app.route('/api/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    post = execute(
        "DELETE FROM posts WHERE id=%s RETURNING id",
        (post_id,)
    )
    if post is None:
        return jsonify({"message": "게시글 없음"}), 404

    return jsonify({"message": "삭제 완료"})


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8001)
