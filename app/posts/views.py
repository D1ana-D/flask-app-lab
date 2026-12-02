from flask import render_template, redirect, url_for, flash, abort, request
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from app import db
from app.users.models import User
from . import posts_bp
from .models import Post, Tag
from .forms import PostForm


@posts_bp.route('/', strict_slashes=False)
def all_posts():
    stmt = (
        select(Post)
        .options(selectinload(Post.user), selectinload(Post.tags))
        .where(Post.is_active == True)
        .order_by(Post.posted.desc())
    )
    posts = db.session.execute(stmt).scalars().all()
    return render_template('posts/posts.html', posts=posts)


@posts_bp.route('/<int:id>')
def detail_post(id):
    stmt = (
        select(Post)
        .options(selectinload(Post.user), selectinload(Post.tags))
        .where(Post.id == id)
    )
    post = db.session.execute(stmt).scalar_one_or_none()
    if post is None:
        abort(404)
    return render_template('posts/detail_post.html', post=post)


@posts_bp.route('/add_post', methods=['GET', 'POST'])
def create_post():
    form = PostForm()
    authors = db.session.execute(select(User).order_by(User.id)).scalars().all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    all_tags = db.session.execute(select(Tag).order_by(Tag.name)).scalars().all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if form.validate_on_submit():
        selected_tags = db.session.execute(
            select(Tag).where(Tag.id.in_(form.tags.data))
        ).scalars().all()

        new_post = Post(
            title=form.title.data,
            content=form.content.data,
            is_active=form.is_active.data,
            posted=form.publish_date.data,
            category=form.category.data,
            user_id=form.author_id.data,
            tags=selected_tags
        )
        db.session.add(new_post)
        db.session.commit()
        flash('Пост успішно додано!', 'success')
        return redirect(url_for('posts.all_posts'))

    return render_template('posts/add_post.html', form=form, page_title='Додати пост')


@posts_bp.route('/<int:id>/edit', methods=['GET', 'POST'])
def update_post(id):
    post = db.session.get(Post, id)
    if post is None:
        abort(404)

    form = PostForm(obj=post)
    authors = db.session.execute(select(User).order_by(User.id)).scalars().all()
    form.author_id.choices = [(author.id, author.username) for author in authors]

    all_tags = db.session.execute(select(Tag).order_by(Tag.name)).scalars().all()
    form.tags.choices = [(tag.id, tag.name) for tag in all_tags]

    if form.validate_on_submit():
        selected_tags = db.session.execute(
            select(Tag).where(Tag.id.in_(form.tags.data))
        ).scalars().all()

        post.title = form.title.data
        post.content = form.content.data
        post.is_active = form.is_active.data
        post.posted = form.publish_date.data
        post.category = form.category.data
        post.user_id = form.author_id.data
        post.tags = selected_tags
        db.session.commit()
        flash('Пост успішно оновлено!', 'success')
        return redirect(url_for('posts.detail_post', id=post.id))
    elif request.method == 'GET':
        form.publish_date.data = post.posted
        form.author_id.data = post.user_id
        form.tags.data = [tag.id for tag in post.tags]

    return render_template('posts/add_post.html', form=form, page_title='Редагувати пост')


@posts_bp.route('/<int:id>/delete', methods=['GET', 'POST'])
def delete_post(id):
    post = db.session.get(Post, id)
    if post is None:
        abort(404)

    if request.method == 'POST':
        db.session.delete(post)
        db.session.commit()
        flash('Пост видалено!', 'info')
        return redirect(url_for('posts.all_posts'))

    return render_template('posts/delete_confirm.html', post=post)