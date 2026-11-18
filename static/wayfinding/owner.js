import {$,api,session,action,array,notice,confirmDialog} from './core.js';
import {setupAccountActions} from './auth.js';

function showInvite(data){
  if(!data.invite_url)return;
  $('invite-result').hidden=false;
  $('invite-link').textContent=data.invite_url;
  $('invite-link').href=data.invite_url;
}

function updateOwnerKpis(users){
  const total=users.length;
  const active=users.filter(u=>u.is_active).length;
  if($('kpi-total-admins'))$('kpi-total-admins').textContent=String(total);
  if($('kpi-active-admins'))$('kpi-active-admins').textContent=String(active);
  if($('kpi-locked-admins'))$('kpi-locked-admins').textContent=String(total-active);
}

async function load(){
  const data=await api('/api/owner/admins');
  const users=array(data,'admins');
  updateOwnerKpis(users);
  $('admin-accounts').replaceChildren();
  $('owner-empty').hidden=users.length>0;

  for(const user of users){
    const row=document.createElement('tr');
    for(const text of [user.username,user.email,user.status||(user.is_active?'Đang hoạt động':'Đã khóa')]){
      const cell=document.createElement('td');
      cell.textContent=text;
      row.append(cell);
    }
    const actions=document.createElement('td');actions.className='table-actions';
    for(const [label,fn] of [
      [user.is_active?'Khóa':'Mở khóa',async()=>{
        if(user.is_active){
          const ok=await confirmDialog({
            title:`Khóa tài khoản ${user.username}`,
            message:`Khóa tài khoản ${user.username}? Các phiên đăng nhập hiện tại sẽ bị thu hồi ngay lập tức.`,
            confirmText:'Khóa tài khoản',
            danger:true,
          });
          if(!ok)return;
        }
        await api(`/api/owner/admins/${user.id}`,{method:'PATCH',body:JSON.stringify({is_active:!user.is_active,confirm_last_admin:true})});
        await load();
      }],
      ['Gửi reset',async()=>{
        const result=await api(`/api/owner/admins/${user.id}/reset`,{method:'POST',body:'{}',loadingText:'Đang tạo liên kết và gửi email…'});
        showInvite(result);
        notice(result.email_sent?'Đã gửi email đặt lại mật khẩu cho Admin.':'Chưa gửi được email (kiểm tra SMTP); hãy gửi liên kết bên dưới cho Admin.');
      }],
      ['Thu hồi',async()=>{
        const ok=await confirmDialog({
          title:`Thu hồi tài khoản ${user.username}`,
          message:`Thu hồi quyền truy cập của ${user.username}? Các phiên đăng nhập sẽ bị vô hiệu.`,
          confirmText:'Thu hồi quyền',
          danger:true,
        });
        if(!ok)return;
        await api(`/api/owner/admins/${user.id}`,{method:'DELETE',body:JSON.stringify({confirm_last_admin:true})});
        await load();
      }],
      ['Xóa',async()=>{
        const ok=await confirmDialog({
          title:`Xóa vĩnh viễn ${user.username}`,
          message:`Xóa vĩnh viễn tài khoản ${user.username} (${user.email}) khỏi hệ thống? Thao tác này không thể hoàn tác.`,
          confirmText:'Xóa vĩnh viễn',
          danger:true,
        });
        if(!ok)return;
        await api(`/api/owner/admins/${user.id}`,{method:'DELETE',body:JSON.stringify({permanent:true,confirm_last_admin:true})});
        notice(`Đã xóa tài khoản ${user.username}.`);
        await load();
      }]
    ]){
      const button=document.createElement('button');
      button.className=label==='Xóa'?'small-button version-del':'small-button';
      button.textContent=label;
      button.addEventListener('click',action(fn));
      actions.append(button);
    }
    row.append(actions);
    $('admin-accounts').append(row);
  }
}

$('invite-form').addEventListener('submit',action(async e=>{
  e.preventDefault();
  const result=await api('/api/owner/admins',{method:'POST',body:JSON.stringify({username:$('invite-username').value,email:$('invite-email').value}),loadingText:'Đang tạo lời mời và gửi email…'});
  showInvite(result);
  $('invite-form').reset();
  await load();
  notice(result.email_sent?'Đã tạo lời mời và gửi email cho Admin.':'Đã tạo lời mời (chưa gửi được email SMTP); hãy gửi liên kết bên dưới.');
}));

$('sidebar-toggle')?.addEventListener('click',()=>$('dash-shell')?.classList.toggle('sidebar-collapsed'));

await action(async()=>{
  const user=await session();
  if(user.role!=='SUPERADMIN'){location.href='/login';return;}
  if($('nav-username'))$('nav-username').textContent=user.username||'superadmin';
  setupAccountActions();
  await load();
})();
