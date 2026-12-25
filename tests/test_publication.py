from http import HTTPStatus

import pytest
from django.urls import reverse

from blog.models import Post


@pytest.mark.django_db
def test_comments_in_admin(admin_client, comment_to_a_post):
    response = admin_client.get(reverse('admin:blog_comment_changelist'))
    assert response.status_code == HTTPStatus.OK
    assert comment_to_a_post in response.context['cl'].result_list


@pytest.mark.django_db
def test_author_can_toggle_publication(user_client, client, published_category):
    create_url = reverse('blog:create_post')
    form = user_client.get(create_url).context['form']
    assert form['is_published'].value() is True
    data = {
        'title': 'Заголовок',
        'text': 'Текст публикации',
        'category': published_category.pk,
        'pub_date': '2024-01-01T12:00',
    }
    assert user_client.post(create_url, data).status_code == HTTPStatus.FOUND
    post = Post.objects.get()
    assert not post.is_published
    detail_url = reverse('blog:post_detail', args=[post.pk])
    assert client.get(detail_url).status_code == HTTPStatus.NOT_FOUND

    edit_url = reverse('blog:edit_post', args=[post.pk])
    response = user_client.post(edit_url, {**data, 'is_published': 'on'})
    assert response.status_code == HTTPStatus.FOUND
    assert client.get(detail_url).status_code == HTTPStatus.OK

    assert user_client.post(edit_url, data).status_code == HTTPStatus.FOUND
    assert client.get(detail_url).status_code == HTTPStatus.NOT_FOUND
    assert user_client.get(detail_url).status_code == HTTPStatus.OK
