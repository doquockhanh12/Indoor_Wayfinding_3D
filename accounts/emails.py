from html import escape
from django.conf import settings
from django.core.mail import send_mail


def _render_html(subtitle, title, greeting, paragraphs, info_rows, cta_label, full_url, note, signature_name, signature_role):
    safe_url = escape(full_url)
    body_paragraphs = ''.join(f'<p style="margin:0 0 14px;color:#2b4a59;">{escape(p)}</p>' for p in paragraphs)
    info_html = ''.join(
        f'<div style="margin-top:4px;"><strong>{escape(k)}:</strong> {escape(v)}</div>'
        for k, v in info_rows
    )
    return f"""<!doctype html>
<html lang="vi">
<body style="margin:0;padding:24px;background:#edf6fa;font-family:'Segoe UI',Arial,sans-serif;color:#173c4b;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:620px;margin:0 auto;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #c7dce5;">
    <tr>
      <td style="background:#087bbd;padding:24px 30px;color:#ffffff;">
        <div style="font-size:22px;font-weight:800;letter-spacing:-0.02em;">Indoor Wayfinding 3D</div>
        <div style="font-size:13px;color:#dff3ff;margin-top:4px;">{escape(subtitle)}</div>
      </td>
    </tr>
    <tr>
      <td style="padding:30px;line-height:1.68;font-size:15px;">
        <h2 style="margin:0 0 16px;font-size:20px;color:#0f4f70;">{escape(title)}</h2>
        <p style="margin:0 0 14px;font-weight:600;color:#173c4b;">{escape(greeting)}</p>
        {body_paragraphs}
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#f3f9fc;border:1px solid #d4e6ef;border-radius:10px;margin:18px 0;">
          <tr>
            <td style="padding:14px 18px;font-size:14px;line-height:1.6;">
              {info_html}
            </td>
          </tr>
        </table>
        <div style="text-align:center;margin:26px 0;">
          <a href="{safe_url}" style="display:inline-block;background:#57ae17;color:#ffffff;text-decoration:none;font-weight:700;font-size:15px;padding:14px 28px;border-radius:9px;">{escape(cta_label)}</a>
        </div>
        <p style="margin:0 0 8px;font-size:13px;color:#4d6c7a;">Nếu nút bấm không hoạt động, vui lòng sao chép và mở liên kết dưới đây bằng trình duyệt:</p>
        <p style="margin:0 0 18px;font-size:12px;word-break:break-all;background:#f7fbfd;padding:10px 12px;border-radius:6px;border:1px solid #dbe8ed;">
          <a href="{safe_url}" style="color:#066a9f;">{safe_url}</a>
        </p>
        <p style="margin:0;font-size:13px;color:#5a7583;">{escape(note)}</p>
      </td>
    </tr>
    <tr>
      <td style="background:#f4f9fc;padding:20px 30px;border-top:1px solid #dbe8ed;font-size:13px;color:#4d6c7a;line-height:1.6;">
        <div>Trân trọng,</div>
        <div style="font-weight:700;color:#173c4b;margin-top:3px;">{escape(signature_name)}</div>
        <div style="font-size:12px;color:#5a7583;">{escape(signature_role)}</div>
      </td>
    </tr>
  </table>
</body>
</html>"""


def send_account_email(request, user, kind, link):
    """Send an invitation or password-reset email for Indoor Wayfinding 3D."""
    if not user.email:
        return False
    full_url = request.build_absolute_uri(link)

    if kind == 'invite':
        subject = '[Indoor Wayfinding 3D] Thư mời tham gia Quản trị viên hệ thống'
        subtitle = 'Nền tảng Bản đồ số & Dẫn đường Trong nhà 3D'
        title = 'Thư mời tham gia Quản trị viên hệ thống'
        greeting = f'Kính gửi {user.username},'
        paragraphs = [
            'Tôi là Đỗ Quốc Khánh, đại diện điều hành hệ thống Indoor Wayfinding 3D — nền tảng bản đồ số trực quan và dẫn đường thông minh trong nhà theo mô hình 3D dành cho các tòa nhà và trung tâm thương mại.',
            'Với mong muốn xây dựng đội ngũ vận hành chuyên nghiệp và chính xác, tôi trân trọng kính mời bạn tham gia hệ thống với vai trò Quản trị viên (Admin). Thông qua cổng quản trị, bạn sẽ trực tiếp đồng hành trong việc nhập và phát hành bản đồ các tầng, thiết lập kết nối thang liên tầng, chuẩn hóa thông tin gian hàng/POI và quản lý hệ thống mã QR định vị.',
            'Để chính thức kích hoạt tài khoản và bắt đầu công việc, kính mời bạn nhấn vào nút bên dưới để thiết lập mật khẩu riêng cho mình:',
        ]
        info_rows = [
            ('Tên đăng nhập', user.username),
            ('Email đăng ký', user.email),
            ('Vai trò', 'Quản trị viên (Admin)'),
            ('Hiệu lực lời mời', '60 phút (liên kết chỉ sử dụng 1 lần)'),
        ]
        cta_label = 'Chấp nhận lời mời & Tạo mật khẩu'
        note = 'Lưu ý: Liên kết kích hoạt mang tính cá nhân và chỉ có giá trị trong 60 phút. Nếu bạn chưa sẵn sàng hoặc nhận nhầm thư mời này, vui lòng bỏ qua email.'
        sig_name = 'Đỗ Quốc Khánh'
        sig_role = 'Đại diện điều hành · Indoor Wayfinding 3D'
    else:
        subject = '[Indoor Wayfinding 3D] Yêu cầu đặt lại mật khẩu tài khoản'
        subtitle = 'Thông báo bảo mật tài khoản'
        title = 'Đặt lại mật khẩu đăng nhập'
        greeting = f'Xin chào {user.username},'
        reason = (
            'Hệ thống Indoor Wayfinding 3D vừa nhận được yêu cầu đặt lại mật khẩu cho tài khoản gắn với địa chỉ email này.'
            if kind == 'forgot'
            else 'Yêu cầu cấp lại mật khẩu cho tài khoản Quản trị viên của bạn trên hệ thống Indoor Wayfinding 3D vừa được khởi tạo.'
        )
        paragraphs = [
            reason,
            'Vui lòng nhấn vào nút bên dưới để thiết lập mật khẩu mới cho tài khoản của bạn:',
        ]
        info_rows = [
            ('Tên đăng nhập', user.username),
            ('Email', user.email),
            ('Thời hạn liên kết', '60 phút (chỉ sử dụng 1 lần)'),
        ]
        cta_label = 'Đặt lại mật khẩu mới'
        note = 'Lưu ý bảo mật: Nếu bạn không thực hiện yêu cầu này, tài khoản của bạn vẫn an toàn — vui lòng bỏ qua email và không chia sẻ liên kết trên cho bất kỳ ai.'
        sig_name = 'Đỗ Quốc Khánh'
        sig_role = 'Hỗ trợ vận hành · Indoor Wayfinding 3D'

    plain_info = '\n'.join(f'- {k}: {v}' for k, v in info_rows)
    plain_body = (
        f'{greeting}\n\n'
        + '\n\n'.join(paragraphs)
        + f'\n\n{plain_info}\n\n{cta_label}: {full_url}\n\n{note}\n\nTrân trọng,\n{sig_name}\n{sig_role}'
    )
    html_body = _render_html(subtitle, title, greeting, paragraphs, info_rows, cta_label, full_url, note, sig_name, sig_role)
    try:
        send_mail(subject, plain_body, settings.DEFAULT_FROM_EMAIL, [user.email], html_message=html_body, fail_silently=False)
        return True
    except Exception:
        return False
