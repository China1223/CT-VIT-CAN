<template>
  <div class="createPost-container">
    <el-form ref="postForm" :model="postForm" :rules="rules" class="form-container">

      <sticky :z-index="10" :class-name="'sub-navbar '+postForm.status">
        <el-button type="info" size="small" style="margin-right: 20px;" icon="el-icon-delete" @click="handleDelete">
          Delte
        <!-- <i class="el-icon-delete" /> -->
        </el-button>

        <el-button type="primary" size="small" style="margin-right: 20px;" icon="el-icon-circle-plus-outline" @click="new_">
          New
        </el-button>

        <CommentDropdown v-model="postForm.right" />
        <!-- <PlatformDropdown v-model="postForm.platforms" /> -->
        <!-- <SourceUrlDropdown v-model="postForm.source_uri" /> -->
        <el-button v-loading="loading" style="margin-left: 10px;" type="success" @click="submitForm">
          save
        </el-button>

        <!--        <el-button v-loading="loading" type="warning" @click="draftForm">
          保存病例
        </el-button> -->
      </sticky>
      <el-row>
        <el-col :span="8">
          <div class="col-1">
            <div>
              <h3>CT image </h3>
            </div>
            <!--            <div v-if='image_show==0' class="image-preview">
               <div   class="image-preview-wrapper">
                 <img :src="`api/${postForm.image_path}`">
               </div>
             </div> -->
            <div v-if="image_show==0" class="cell">
              <img class="image-show" :src="`/api/${postForm.image_path}`">
            </div>
            <div v-if="image_show==1" class="image-preview">
              <div class="image-preview-wrapper">
                <img :src="image_base64">
                <div class="image-preview-action">
                  <i class="el-icon-delete" @click="rmImage" />
                </div>
              </div>
            </div>
            <!--            <div v-if='image_show==1' class="cell">
              <img class="image-show" :src="image_base64">
            </div> -->
            <div v-if="image_show==2">
              <el-upload
                :data="dataObj"
                :multiple="false"
                :show-file-list="false"
                :on-success="handleImageSuccess"
                class="image-uploader"
                drag
                action="/api/upload"
              >
                <i class="el-icon-upload" />
                <div class="el-upload__text">
                  将文件拖到此处，或<em>点击上传</em>
                </div>
              </el-upload>
            </div>
            <div v-if="image_show==1" class="cell">
              <el-button type="primary" size="small" icon="el-icon-edit" @click="camExplain()">
                explain
              </el-button>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <!-- explain -->
          <div class="col-1">
            <div>
              <h3>CAM Explain </h3>
            </div>
            <div class="cell">
              <img v-show="postForm.result_path" class="image-show" :src="`/api/${postForm.result_path}`">
            </div>

            <!-- <div v-if='image_show<2' @click="camExplain()">111explain</div> -->
          </div>
        </el-col>
        <el-col :span="8">
          <div class="col-1">
            <div>
              <h3>{{ postForm.disease_name }}</h3>
            </div>
            <!--            <div class="cell">
              <h4>
                {{postForm.disease_name}}
              </h4>
            </div> -->
            <div class="cell">
              {{ postForm.advice_article }}
            </div>
          </div>

        </el-col>
      </el-row>

      <el-row>
        <div style="padding: 30px;">
          <el-form-item style="margin-bottom: 40px;" prop="title">
            <MDinput v-model="postForm.doctor" :maxlength="100" name="doctor">
              Doctor:
            </MDinput>
          </el-form-item>
          <el-form-item prop="content" style="margin-bottom: 30px;">
            <Tinymce ref="editor" v-model="postForm.content" :height="400" />
          </el-form-item>
        </div>

      </el-row>

    </el-form>
  </div>
</template>

<script>
import Tinymce from '@/components/Tinymce'
import { Upload } from './Dropdown'
import MDinput from '@/components/MDinput'
import Sticky from '@/components/Sticky' // 粘性header组件
import { validURL } from '@/utils/validate'
import { fetchArticle } from '@/api/article'
import { searchUser } from '@/api/remote-search'
import Warning from './Warning'
import { CommentDropdown, PlatformDropdown, SourceUrlDropdown } from './Dropdown'
import axios from 'axios'
const defaultForm = {
  status: 'draft',
  title: '', // 文章题目
  content: '', // 文章内容
  content_short: '', // 文章摘要
  source_uri: '', // 文章外链
  image_uri: '', // 文章图片
  display_time: undefined, // 前台展示时间
  id: undefined,
  platforms: ['a-platform'],
  comment_disabled: false,
  importance: 0
}

export default {
  name: 'ArticleDetail',
  components: { Tinymce, MDinput, Upload, Sticky, Warning, CommentDropdown, PlatformDropdown, SourceUrlDropdown },
  props: {
    isEdit: {
      type: Boolean,

      default: false
    }
  },
  data() {
    const validateRequire = (rule, value, callback) => {
      if (value === '') {
        this.$message({
          message: rule.field + '为必传项',
          type: 'error'
        })
        callback(new Error(rule.field + '为必传项'))
      } else {
        callback()
      }
    }
    const validateSourceUri = (rule, value, callback) => {
      if (value) {
        if (validURL(value)) {
          callback()
        } else {
          this.$message({
            message: '外链url填写不正确',
            type: 'error'
          })
          callback(new Error('外链url填写不正确'))
        }
      } else {
        callback()
      }
    }
    return {
      postForm: Object.assign({}, defaultForm),
      loading: false,
      userListOptions: [],
      image_path: '',
      image_base64: '',
      image_show: 2,
      rules: {
        // image_uri: [{ validator: validateRequire }],
        // title: [{ validator: validateRequire }],
        // content: [{ validator: validateRequire }],
        // source_uri: [{ validator: validateSourceUri, trigger: 'blur' }]
      },
      tempRoute: {}
    }
  },
  computed: {
    contentShortLength() {
      return this.postForm.content_short.length
    },
    displayTime: {
      // set and get is useful when the data
      // returned by the back end api is different from the front end
      // back end return => "2013-06-25 06:59:25"
      // front end need timestamp => 1372114765000
      get() {
        return (+new Date(this.postForm.display_time))
      },
      set(val) {
        this.postForm.display_time = new Date(val)
      }
    }
  },
  created() {
    if (this.isEdit) {
      const id = this.$route.params && this.$route.params.id
      // this.fetchData(id)
      console.log('create')

      this.fetchItem(id)
    }

    // Why need to make a copy of this.$route here?
    // Because if you enter this page and quickly switch tag, may be in the execution of the setTagsViewTitle function, this.$route is no longer pointing to the current page
    // https://github.com/PanJiaChen/vue-element-admin/issues/1221
    this.tempRoute = Object.assign({}, this.$route)
  },
  methods: {
    new_() {
      this.image_path = ''
      this.image_base64 = ''
      this.image_show = 2
      this.postForm = ''
      this.postForm.content = ''
      this.content = ''
    },
    handleDelete() {
      if (this.image_show > 0) {
        this.$message({
          message: 'no explain!',
          type: 'warning'
        })
      } else {
        const id = this.$route.params && this.$route.params.id
        this.$confirm('Confirm to remove this data?', 'Warning', {
          confirmButtonText: 'Delete',
          cancelButtonText: 'Cancel',
          type: 'warning'
        })
          .then(async() => {
            this.loading = true
            this.postForm.status = 'published'
            var that = this
            console.log('+6+6+6+')
            axios.post('/api/del_data/' + id)
              .then(function(response) {
                console.log(response)
                console.log('------')
                that.$notify({
                  title: 'delete',
                  message: response.data.message,
                  type: 'warning',
                  duration: 2000
                })
                // that.$message({
                //   type: 'success',
                //   message: 'Delete succed!'
                // })
                that.loading = false
                that.new_()
              })
              .catch(function(error) {
                console.log(error)
              })

            // await deleteRole(row.key)
            // this.rolesList.splice($index, 1)
            // this.$message({
            //   type: 'success',
            //   message: 'Delete succed!'
            // })
          })
          .catch(err => { console.error(err) })
      }
    },

    handleImageSuccess(file) {
      // this.emitInput(file.files.file)
      console.log(file)
      console.log(file.image_path)
      this.image_path = file.image_path
      this.image_base64 = file.base64
      this.image_show = 1
      console.log(this.image_show)
    },
    rmImage() {
      console.log('rmImage')
      this.image_path = ''
      this.image_base64 = ''
      this.image_show = 2
    },
    camExplain() {
      // this.listLoading = true
      var that = this
      axios.post('/api/vitexplain2', {
        image_path: this.image_path
      })
        .then(function(response) {
          console.log(response)
          console.log(response.data.data)
          if (!that.postForm.doctor) {
            that.postForm = response.data.data
            that.postForm.doctor = 'ai doctor'
          } else {
            var doctor = that.postForm.doctor
            that.postForm = response.data.data
            that.postForm.doctor = doctor
          }

          that.image_show = 0
        })
        .catch(function(error) {
          console.log(error)
        })
      // fetchList(this.listQuery).then(response => {
      //   this.list = response.data.items
      //   this.total = response.data.total
      //   this.listLoading = false
      // })
    },
    fetchItem(id) {
      // this.listLoading = true
      var that = this
      axios.post('/api/get_item/' + id, {
        username: 'admin'
      })
        .then(function(response) {
          console.log(response)
          console.log(response.data.data)
          that.postForm = response.data.data
          that.image_path = that.postForm.image_path
          that.image_show = 0
          // d = response.data
          // console.log(d);

          // that.total = response.data.data.total
          // that.list = response.data.data.data_list
          // that.listLoading = false
        })
        .catch(function(error) {
          console.log(error)
        })
      // fetchList(this.listQuery).then(response => {
      //   this.list = response.data.items
      //   this.total = response.data.total
      //   this.listLoading = false
      // })
    },
    //    fetchData(id) {
    //      fetchArticle(id).then(response => {
    //        this.postForm = response.data

    //        // just for test
    //        this.postForm.disease_name
    // += `   Article Id:${this.postForm.id}`
    //        this.postForm.content_short += `   Article Id:${this.postForm.id}`

    //        // set tagsview title
    //        this.setTagsViewTitle()

    //        // set page title
    //        this.setPageTitle()
    //      }).catch(err => {
    //        console.log(err)
    //      })
    //    },
    setTagsViewTitle() {
      const title = 'Edit Article'
      const route = Object.assign({}, this.tempRoute, { title: `${title}-${this.postForm.id}` })
      this.$store.dispatch('tagsView/updateVisitedView', route)
    },
    setPageTitle() {
      const title = 'Edit Article'
      document.title = `${title} - ${this.postForm.id}`
    },
    submitForm() {
      // this.$refs.postForm.validate(valid => {
      //   if (valid) {
      if (this.image_show > 0) {
        this.$message({
          message: 'no explain!',
          type: 'warning'
        })
        // this.$notify({
        //   title: 'error',
        //   message: 'no explain!',
        //   type: 'error',
        //   duration: 2000
        // })
      } else {
        this.loading = true
        this.postForm.status = 'published'
        var that = this
        axios.post('/api/save_explain', this.postForm)
          .then(function(response) {
            console.log(response)
            console.log('------')
            console.log(response.data.data)
            that.postForm = response.data.data
            that.image_path = that.postForm.image_path
            that.image_show = 0
            that.$notify({
              title: 'success',
              message: response.data.message,
              type: 'success',
              duration: 2000
            })
            that.loading = false
          })
          .catch(function(error) {
            console.log(error)
          })
      }
      //   } else {
      //     console.log('error submit!!')
      //     return false
      //   }
      // })
    },
    draftForm() {
      if (this.postForm.content.length === 0 || this.postForm.disease_name.length === 0) {
        this.$message({
          message: '请填写必要的标题和内容',
          type: 'warning'
        })
        return
      }
      this.$message({
        message: '保存成功',
        type: 'success',
        showClose: true,
        duration: 1000
      })
      this.postForm.status = 'draft'
    },
    getRemoteUserList(query) {
      searchUser(query).then(response => {
        if (!response.data.items) return
        this.userListOptions = response.data.items.map(v => v.name)
      })
    }
  }
}
</script>

<style lang="scss" scoped>
@import "~@/styles/mixin.scss";

.createPost-container {
  position: relative;

  .createPost-main-container {
    padding: 40px 45px 20px 50px;

    .postInfo-container {
      position: relative;
      @include clearfix;
      margin-bottom: 10px;

      .postInfo-container-item {
        float: left;
      }
    }
  }

  .word-counter {
    width: 40px;
    position: absolute;
    right: 10px;
    top: 0px;
  }
}

.article-textarea ::v-deep {
  textarea {
    padding-right: 40px;
    resize: none;
    border: none;
    border-radius: 0px;
    border-bottom: 1px solid #bfcbd9;
  }
}
.col-1{
  display: flex;
  flex-direction: column;
  padding:30px;
  padding-top: 100px;
  align-items: center;
  .image-preview {
    width: 100%;
    // height: 200px;
    position: relative;
    border: 1px dashed #d9d9d9;
    // float: left;
    // margin-left: 50px;
    .image-preview-wrapper {
      position: relative;
      width: 100%;
      height: 100%;
      img {
        width: 100%;
        height: 100%;
      }
    }
    .image-preview-action {
      position: absolute;
      width: 100%;
      height: 100%;
      left: 0;
      top: 0;
      cursor: default;
      text-align: center;
      color: #fff;
      opacity: 0;
      font-size: 20px;
      background-color: rgba(0, 0, 0, .5);
      transition: opacity .3s;
      cursor: pointer;
      text-align: center;
      line-height: 200px;
      .el-icon-delete {
        font-size: 36px;
      }
    }
    &:hover {
      .image-preview-action {
        opacity: 1;
      }
    }
  }
  .cell{
    margin: 50px;
    // .image-show{width:100%}
  }
}
</style>
